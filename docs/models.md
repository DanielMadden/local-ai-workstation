# Model Guide

This is practical guidance for the models currently installed on this Mac. It is based on the model families' public positioning plus local-use expectations, not a claim that one benchmark tells the whole story.

## Short Version

Use these defaults:

| Task | Start with |
| --- | --- |
| Coding agent / repo work | `qwen3-coder:30b` |
| Hard reasoning / careful critique | `gpt-oss:120b` |
| Images / screenshots / visual layout | `qwen2.5vl:latest` |
| Everyday chat | `qwen3-coder:30b` first, `gpt-oss:120b` when quality matters |
| Strict JSON / structured output | `qwen3-coder:30b` or `gpt-oss:120b` |
| RAG / semantic search | `qwen3-embedding:latest` |

Current retention call:

| Model | Recommendation |
| --- | --- |
| `qwen3-coder:30b` | Keep as the default local model. |
| `gpt-oss:120b` | Keep as the high-quality local reasoner. |
| `qwen3-embedding:latest` | Keep for RAG/semantic search. |
| `qwen2.5vl:latest` | Keep as the local vision model. |
| `glm-4.7-flash:q8_0` | Removed after benchmarking. |
| `gemma4:31b-mlx` | Removed after benchmarking. |
| `qwen3.5:27b-q8_0` | Removed after benchmarking. |

The sampled advanced benchmark strengthened the split: `gpt-oss:120b` passed every coding/reasoning/JSON/RAG task, while `qwen3-coder:30b` was much faster and missed one edge case. See `docs/advanced-benchmark-results-2026-05-24.md`.

## `qwen3-coder:30b`

Best for:

- code generation
- debugging
- explaining unfamiliar repos
- structured implementation plans
- agent-like workflows where a model needs to reason over files and commands

Why it was chosen for Codex/Claude Code-like behavior:

- coder-specialized models tend to beat general chat models at repo-local programming tasks
- 30B-class models are large enough to handle nontrivial code reasoning while still being usable on this Mac
- it is likely to be faster and more responsive than the 120B model for iterative coding

Tradeoffs:

- weaker than the best frontier cloud models
- can still hallucinate APIs or miss subtle architectural constraints
- needs a tool harness for file edits, shell commands, tests, and browsing

## `gpt-oss:120b`

Best for:

- harder reasoning
- architectural tradeoffs
- multi-step planning
- careful critique
- broad general knowledge where speed is less important

Why it matters:

- OpenAI describes `gpt-oss-120b` as its more capable open-weight reasoning model.
- It is large enough to be a serious local reasoning option on a 128 GB unified-memory Mac.

Tradeoffs:

- slower and heavier than the 30B models
- text-only
- still needs a tool layer for current facts and computer actions
- may not be the best coding model despite being larger

## `qwen2.5vl:latest`

Best for:

- understanding screenshots and images
- OCR-like reading of visible text
- visual layout and spatial inspection
- supplying visual reasoning to Screen Agent

Why it is separate from the default model:

- the installed Ollama build advertises vision but not tool calling
- it is an 8.3B Q4 model, much smaller than the two main text agents
- it was not included in the local coding/reasoning benchmark, so no quality
  ranking against those models is claimed

Tradeoffs:

- weaker choice for deep coding, architecture, and difficult reasoning
- use Qwen Coder or GPT-OSS after extracting the relevant visual facts when a
  task also requires extensive tools or code changes

## `gemma4:31b-mlx`

Status: removed from local Ollama storage after benchmarking.

Best for:

- general chat and writing experiments
- testing Google's Gemma family locally
- comparison against other local model families

Why it is not a default here:

- In the warmed local benchmark, it was the slowest practical chat candidate.
- It wrapped JSON in Markdown fences despite a strict "return only valid JSON" prompt.
- `qwen3-coder:30b` and `gpt-oss:120b` covered the tested jobs better.

Tradeoffs:

- not primarily a coding-agent model
- may be less reliable than Qwen Coder for repo edits
- benchmark claims vary by quantization, runtime, prompt, and task

## `qwen3.5:27b-q8_0`

Status: removed from local Ollama storage after benchmarking.

Best for:

- general assistant work
- reasoning where you want a smaller/faster alternative to `gpt-oss:120b`
- structured answers
- everyday technical discussion

Tradeoffs:

- less coding-specialized than Qwen Coder
- likely less capable than the 120B model on very hard reasoning
- first-pass local benchmark latency was too slow for interactive use in this setup

## `glm-4.7-flash:q8_0`

Status: removed from local Ollama storage after benchmarking.

Best for:

- multilingual experiments
- summaries
- lightweight analysis
- drafts where speed matters more than maximum depth

Tradeoffs:

- "flash" models usually optimize latency and throughput, not maximum reasoning depth
- use a stronger model for final decisions or complex code changes
- in the warmed local benchmark, it was slower wall-clock than `qwen3-coder:30b` and `gpt-oss:120b`
- it did not reliably follow strict JSON-only output instructions

## `qwen3-embedding:latest`

This is not a chat model. It turns text into vectors for semantic search.

Use it for:

- retrieval-augmented generation
- indexing documents
- searching local notes or code semantically
- matching similar chunks of text

In a RAG workflow:

1. documents are split into chunks
2. chunks are embedded with `qwen3-embedding`
3. the most relevant chunks are retrieved for a question
4. a chat model answers using those chunks as context

## Expected Intelligence Compared With Cloud Models

Local models are now good enough for real work, especially with 128 GB unified memory, but they are still uneven.

You should expect:

- good coding help from `qwen3-coder:30b`
- strong local reasoning from `gpt-oss:120b`
- good daily chat from Gemma/Qwen/GLM
- more mistakes than top hosted models on subtle, long, or adversarial tasks
- weaker autonomous agent behavior unless the tool harness is strong

The biggest gap is not just raw model intelligence. It is the surrounding system:

- context management
- tool use
- file editing
- test execution
- browser/search quality
- long-running task memory
- retry behavior

That is why Open WebUI plus SearXNG helps for chat, but it is not the same as a full Codex/Claude Code agent inside a repo.

## How To Evaluate Them Yourself

For each model, test the same prompts:

1. Explain this codebase from scratch.
2. Find a bug and propose a patch.
3. Write a small feature and tests.
4. Summarize a long document.
5. Answer a current-facts question with web search enabled.
6. Solve a multi-step reasoning problem and show assumptions.

Judge:

- correctness
- latency
- ability to follow constraints
- whether it asks useful clarifying questions
- whether it invents facts
- whether its code passes tests

Benchmarks are useful filters, but your own workload is the final benchmark.

## Public Benchmark Context

Useful places to compare models:

- Artificial Analysis: https://artificialanalysis.ai/
- LMSYS Chatbot Arena: https://lmarena.ai/
- SWE-bench: https://www.swebench.com/
- LiveCodeBench: https://livecodebench.github.io/
- OpenRouter model pages: https://openrouter.ai/models
- Papers with Code: https://paperswithcode.com/

Prefer benchmark results that disclose:

- exact model version
- quantization
- runtime
- prompt format
- sampling settings
- hardware
- whether tools were allowed

Without those details, model comparisons can be misleading.

## OpenClaw UI Labels

The local OpenClaw launcher installs descriptive picker aliases:

| Picker label | Model |
| --- | --- |
| `FAST-Code-Tools` | `ollama/qwen3-coder:30b` |
| `BEST-Reasoning-Review` | `ollama/gpt-oss:120b` |
| `VISION-Images-Screenshots` | `ollama/qwen2.5vl:latest` |

The isolated browser also loads the **OpenClaw Local Model Guide** extension.
Its **Model Guide** button opens the strengths/weaknesses cards inside the
Control UI and adds one-line guidance to model-picker rows. The embedding model
appears in the guide but remains excluded from the chat picker because it is a
retrieval model, not a conversational model.
