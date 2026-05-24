#!/usr/bin/env python3
import argparse
import json
import statistics
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_MODELS = [
    "qwen3-coder:30b",
    "gpt-oss:120b",
    "gemma4:31b-mlx",
    "qwen3.5:27b-q8_0",
    "glm-4.7-flash:q8_0",
]


def load_prompts(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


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


def run_once(base_url, model, prompt, timeout, num_ctx, temperature, save_response):
    started = time.perf_counter()
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_ctx": num_ctx,
        },
    }
    data = post_json(f"{base_url}/api/generate", payload, timeout)
    elapsed = time.perf_counter() - started

    eval_count = data.get("eval_count") or 0
    eval_duration = data.get("eval_duration") or 0
    prompt_eval_count = data.get("prompt_eval_count") or 0
    prompt_eval_duration = data.get("prompt_eval_duration") or 0

    tokens_per_second = None
    if eval_count and eval_duration:
        tokens_per_second = eval_count / (eval_duration / 1_000_000_000)

    prompt_tokens_per_second = None
    if prompt_eval_count and prompt_eval_duration:
        prompt_tokens_per_second = prompt_eval_count / (prompt_eval_duration / 1_000_000_000)

    response = data.get("response", "")
    row = {
        "elapsed_seconds": elapsed,
        "eval_count": eval_count,
        "eval_duration_ns": eval_duration,
        "tokens_per_second": tokens_per_second,
        "prompt_eval_count": prompt_eval_count,
        "prompt_eval_duration_ns": prompt_eval_duration,
        "prompt_tokens_per_second": prompt_tokens_per_second,
        "response_chars": len(response),
        "response_preview": response[:500],
        "done_reason": data.get("done_reason"),
    }
    if save_response:
        row["response"] = response
    return row


def summarize(results):
    by_key = {}
    for row in results:
        key = (row["model"], row["prompt_id"])
        by_key.setdefault(key, []).append(row)

    summaries = []
    for (model, prompt_id), rows in sorted(by_key.items()):
        elapsed = [r["elapsed_seconds"] for r in rows if r.get("ok")]
        tps = [r["tokens_per_second"] for r in rows if r.get("ok") and r.get("tokens_per_second")]
        summaries.append(
            {
                "model": model,
                "prompt_id": prompt_id,
                "runs": len(rows),
                "ok_runs": len(elapsed),
                "median_elapsed_seconds": statistics.median(elapsed) if elapsed else None,
                "median_tokens_per_second": statistics.median(tps) if tps else None,
            }
        )
    return summaries


def main():
    parser = argparse.ArgumentParser(description="Benchmark installed Ollama models.")
    parser.add_argument("--base-url", default="http://localhost:11434")
    parser.add_argument("--prompts", default="benchmarks/prompts.json")
    parser.add_argument("--out", default="benchmarks/results.jsonl")
    parser.add_argument("--summary", default="benchmarks/summary.json")
    parser.add_argument("--models", nargs="*", default=DEFAULT_MODELS)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--num-ctx", type=int, default=4096)
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument(
        "--save-responses",
        action="store_true",
        help=(
            "Store full model responses in the JSONL output for local quality review. "
            "Use ignored benchmark files for raw output, then summarize durable findings in docs/."
        ),
    )
    args = parser.parse_args()

    prompts = load_prompts(args.prompts)
    out_path = Path(args.out)
    summary_path = Path(args.summary)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    all_rows = []
    with out_path.open("a", encoding="utf-8") as out:
        for model in args.models:
            for prompt in prompts:
                for run_index in range(args.repeat):
                    row = {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "model": model,
                        "prompt_id": prompt["id"],
                        "category": prompt["category"],
                        "run_index": run_index,
                    }
                    print(f"Running {model} / {prompt['id']} / run {run_index + 1}")
                    try:
                        row.update(
                            run_once(
                                args.base_url,
                                model,
                                prompt["prompt"],
                                args.timeout,
                                args.num_ctx,
                                args.temperature,
                                args.save_responses,
                            )
                        )
                        row["ok"] = True
                    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                        row["ok"] = False
                        row["error"] = repr(exc)
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    out.flush()
                    all_rows.append(row)

    summaries = summarize(all_rows)
    summary_path.write_text(json.dumps(summaries, indent=2), encoding="utf-8")

    print("\nSummary")
    for item in summaries:
        elapsed = item["median_elapsed_seconds"]
        tps = item["median_tokens_per_second"]
        elapsed_text = f"{elapsed:.2f}s" if elapsed is not None else "failed"
        tps_text = f"{tps:.2f} tok/s" if tps is not None else "n/a"
        print(f"{item['model']} {item['prompt_id']}: {elapsed_text}, {tps_text}")


if __name__ == "__main__":
    main()
