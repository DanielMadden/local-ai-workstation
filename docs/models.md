# Model Guide

This is practical guidance for the models currently installed on this Mac. It is based on the model families' public positioning plus local-use expectations, not a claim that one benchmark tells the whole story.

## Short Version

Use these defaults:

| Task | Start with |
| --- | --- |
| Coding agent / repo work | `qwen3-coder:30b` |
| Hard reasoning | `gpt-oss:120b` |
| Everyday chat | `gemma4:31b-mlx` or `qwen3.5:27b-q8_0` |
| Fast drafts | `glm-4.7-flash:q8_0` |
| RAG / semantic search | `qwen3-embedding:latest` |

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

## `gemma4:31b-mlx`

Best for:

- general chat
- writing and editing
- instruction-following
- testing Google's Gemma family locally
- balanced quality and speed

Why keep it:

- Google's Gemma line is designed for open/local use.
- The MLX build should be well suited to Apple Silicon.
- It is a good daily-driver candidate when `gpt-oss:120b` feels too slow.

Tradeoffs:

- not primarily a coding-agent model
- may be less reliable than Qwen Coder for repo edits
- benchmark claims vary by quantization, runtime, prompt, and task

## `qwen3.5:27b-q8_0`

Best for:

- general assistant work
- reasoning where you want a smaller/faster alternative to `gpt-oss:120b`
- structured answers
- everyday technical discussion

Tradeoffs:

- less coding-specialized than Qwen Coder
- likely less capable than the 120B model on very hard reasoning

## `glm-4.7-flash:q8_0`

Best for:

- fast assistant responses
- summaries
- lightweight analysis
- multilingual tasks
- drafts where speed matters more than maximum depth

Tradeoffs:

- "flash" models usually optimize latency and throughput, not maximum reasoning depth
- use a stronger model for final decisions or complex code changes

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
