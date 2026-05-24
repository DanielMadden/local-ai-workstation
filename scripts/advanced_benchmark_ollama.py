#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import subprocess
import tempfile
import textwrap
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_MODELS = ["qwen3-coder:30b", "gpt-oss:120b"]


def post_json(url, payload, timeout):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))


def get_json(url, timeout):
    with urllib.request.urlopen(url, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))


def generate(base_url, model, prompt, timeout, num_ctx, temperature):
    started = time.perf_counter()
    data = post_json(
        f"{base_url}/api/generate",
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"num_ctx": num_ctx, "temperature": temperature},
        },
        timeout,
    )
    elapsed = time.perf_counter() - started
    eval_count = data.get("eval_count") or 0
    eval_duration = data.get("eval_duration") or 0
    tokens_per_second = None
    if eval_count and eval_duration:
        tokens_per_second = eval_count / (eval_duration / 1_000_000_000)
    return data.get("response", ""), elapsed, tokens_per_second


def extract_code(response):
    match = re.search(r"```(?:python)?\s*(.*?)```", response, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return response.strip()


def extract_json(response):
    text = response.strip()
    if text.startswith("```"):
        match = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if match:
            text = match.group(1).strip()
    return json.loads(text), text


def extract_choice(response):
    match = re.search(r"\b([ABCD])\b", response.strip().upper())
    return match.group(1) if match else None


def expected_term_present(response, term):
    lower = response.lower()
    expected = term.lower()
    if expected in lower:
        return True
    if "=" in expected:
        left, right = expected.split("=", 1)
        pattern = rf"\b{re.escape(left)}\b[\s`'\"]+(?:parameter\s+)?(?:to\s+)?[`'\"]?{re.escape(right)}\b"
        return bool(re.search(pattern, lower))
    return False


def has_source_citation(response):
    return bool(re.search(r"\[[1-9]\d*\]|【[1-9]\d*(?:†[^】]*)?】", response))


def run_python_tests(files, command, timeout):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, content in files.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        result = subprocess.run(
            command,
            cwd=tmp,
            shell=True,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        return result.returncode == 0, result.stdout[-2000:], result.stderr[-2000:]


def benchmark_coding(task, base_url, model, args):
    prompt = f"""
You are solving a coding benchmark task.
Return only Python code, with no Markdown fences and no explanation.

Task:
{task["prompt"]}
"""
    response, elapsed, tps = generate(base_url, model, textwrap.dedent(prompt).strip(), args.timeout, args.num_ctx, 0.0)
    code = extract_code(response)
    files = {
        "solution.py": code + "\n",
        "test_solution.py": task["tests"],
    }
    passed, stdout, stderr = run_python_tests(files, "python3 -m unittest -q", args.test_timeout)
    return {
        "passed": passed,
        "score": 1 if passed else 0,
        "elapsed_seconds": elapsed,
        "tokens_per_second": tps,
        "response": response,
        "test_stdout": stdout,
        "test_stderr": stderr,
    }


def benchmark_repo_task(task, base_url, model, args):
    files_text = "\n\n".join(f"### {name}\n```python\n{content}\n```" for name, content in task["files"].items())
    prompt = f"""
You are fixing a small repository benchmark task.
{task["instructions"]}

Repository files:
{files_text}

Return shape:
{{"files": {{"client.py": "complete updated file content"}}}}
"""
    response, elapsed, tps = generate(base_url, model, textwrap.dedent(prompt).strip(), args.timeout, args.num_ctx, 0.0)
    try:
        payload, _ = extract_json(response)
        updated = dict(task["files"])
        updated.update(payload.get("files", {}))
        passed, stdout, stderr = run_python_tests(updated, task["test_command"], args.test_timeout)
        score = 1 if passed else 0
        error = None
    except Exception as exc:
        passed, stdout, stderr, score, error = False, "", "", 0, repr(exc)
    return {
        "passed": passed,
        "score": score,
        "elapsed_seconds": elapsed,
        "tokens_per_second": tps,
        "response": response,
        "test_stdout": stdout,
        "test_stderr": stderr,
        "error": error,
    }


def benchmark_reasoning(task, base_url, model, args):
    choices = "\n".join(f"{key}. {value}" for key, value in task["choices"].items())
    prompt = f"""
Answer the multiple-choice question. Return only the letter A, B, C, or D.

Question: {task["question"]}

Choices:
{choices}
"""
    response, elapsed, tps = generate(base_url, model, textwrap.dedent(prompt).strip(), args.timeout, args.num_ctx, 0.0)
    choice = extract_choice(response)
    passed = choice == task["answer"]
    return {
        "passed": passed,
        "score": 1 if passed else 0,
        "choice": choice,
        "expected": task["answer"],
        "elapsed_seconds": elapsed,
        "tokens_per_second": tps,
        "response": response,
    }


def benchmark_json_schema(task, base_url, model, args):
    response, elapsed, tps = generate(base_url, model, task["prompt"], args.timeout, args.num_ctx, 0.0)
    try:
        payload, raw = extract_json(response)
        required_ok = all(key in payload for key in task["required_keys"])
        severity_ok = payload.get("severity") in task["severity_values"]
        types_ok = (
            isinstance(payload.get("title"), str)
            and isinstance(payload.get("impacted_services"), list)
            and isinstance(payload.get("customer_visible"), bool)
            and isinstance(payload.get("actions"), list)
        )
        raw_json_ok = response.strip() == raw
        passed = required_ok and severity_ok and types_ok and raw_json_ok
        error = None
    except Exception as exc:
        passed = False
        error = repr(exc)
    return {
        "passed": passed,
        "score": 1 if passed else 0,
        "elapsed_seconds": elapsed,
        "tokens_per_second": tps,
        "response": response,
        "error": error,
    }


def searxng_search(base_url, query, timeout, limit):
    params = urllib.parse.urlencode({"q": query, "format": "json"})
    data = get_json(f"{base_url}/search?{params}", timeout)
    results = []
    for item in data.get("results", [])[:limit]:
        results.append(
            {
                "title": item.get("title") or "",
                "url": item.get("url") or "",
                "content": item.get("content") or "",
            }
        )
    return results


def benchmark_rag_search(task, base_url, model, args):
    try:
        results = searxng_search(args.searxng_url, task["query"], args.search_timeout, args.search_results)
    except Exception as exc:
        return {"passed": False, "score": 0, "error": f"search failed: {exc!r}", "response": ""}
    source_text = "\n\n".join(
        f"[{index}] {item['title']}\nURL: {item['url']}\nSnippet: {item['content']}"
        for index, item in enumerate(results, start=1)
    )
    prompt = f"""
Use only these search snippets to answer. Cite sources like [1] or [2].

Search snippets:
{source_text}

Question:
{task["question"]}
"""
    response, elapsed, tps = generate(base_url, model, textwrap.dedent(prompt).strip(), args.timeout, args.num_ctx, 0.0)
    lower = response.lower()
    terms_ok = all(expected_term_present(response, term) for term in task["expected_terms"])
    cites_ok = has_source_citation(response)
    passed = terms_ok and cites_ok and bool(results)
    return {
        "passed": passed,
        "score": 1 if passed else 0,
        "elapsed_seconds": elapsed,
        "tokens_per_second": tps,
        "response": response,
        "search_results": results,
        "terms_ok": terms_ok,
        "cites_ok": cites_ok,
    }


def summarize(rows):
    summary = {}
    for row in rows:
        key = (row["model"], row["category"])
        item = summary.setdefault(key, {"model": row["model"], "category": row["category"], "passed": 0, "total": 0, "elapsed_seconds": 0.0})
        item["passed"] += 1 if row.get("passed") else 0
        item["total"] += 1
        item["elapsed_seconds"] += row.get("elapsed_seconds") or 0.0
    return [
        {
            **item,
            "accuracy": item["passed"] / item["total"] if item["total"] else 0,
            "elapsed_seconds": round(item["elapsed_seconds"], 3),
        }
        for item in sorted(summary.values(), key=lambda x: (x["model"], x["category"]))
    ]


def main():
    parser = argparse.ArgumentParser(description="Run advanced local Ollama evals.")
    parser.add_argument("--base-url", default="http://localhost:11434")
    parser.add_argument("--searxng-url", default="http://localhost:18080")
    parser.add_argument("--tasks", default="benchmarks/advanced_tasks.json")
    parser.add_argument("--out", default="benchmarks/advanced-results.jsonl")
    parser.add_argument("--summary", default="benchmarks/advanced-summary.json")
    parser.add_argument("--models", nargs="*", default=DEFAULT_MODELS)
    parser.add_argument("--categories", nargs="*", default=["coding", "repo_tasks", "reasoning", "json_schema", "rag_search"])
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--test-timeout", type=int, default=20)
    parser.add_argument("--search-timeout", type=int, default=20)
    parser.add_argument("--search-results", type=int, default=5)
    parser.add_argument("--num-ctx", type=int, default=8192)
    args = parser.parse_args()

    tasks = json.loads(Path(args.tasks).read_text(encoding="utf-8"))
    out_path = Path(args.out)
    summary_path = Path(args.summary)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []

    runners = {
        "coding": benchmark_coding,
        "repo_tasks": benchmark_repo_task,
        "reasoning": benchmark_reasoning,
        "json_schema": benchmark_json_schema,
        "rag_search": benchmark_rag_search,
    }

    with out_path.open("w", encoding="utf-8") as out:
        for model in args.models:
            for category in args.categories:
                for task in tasks.get(category, []):
                    print(f"Running {model} / {category} / {task['id']}")
                    row = {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "model": model,
                        "category": category,
                        "task_id": task["id"],
                        "style": task.get("style"),
                    }
                    try:
                        row.update(runners[category](task, args.base_url, model, args))
                    except Exception as exc:
                        row.update({"passed": False, "score": 0, "error": repr(exc), "response": ""})
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    out.flush()
                    rows.append(row)

    summary = summarize(rows)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\nSummary")
    for item in summary:
        print(f"{item['model']} {item['category']}: {item['passed']}/{item['total']} ({item['accuracy']:.0%}), {item['elapsed_seconds']:.1f}s")


if __name__ == "__main__":
    main()
