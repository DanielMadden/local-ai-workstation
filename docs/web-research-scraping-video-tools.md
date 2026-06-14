# Web Research, Scraping, Browser, and Video Tools

Research date: 2026-05-24

## Executive Summary

The local workstation currently has private metasearch through SearXNG, but that is only the search layer. It does not give a model full website reading, crawling, JavaScript rendering, browser interaction, or YouTube/video understanding.

Use four tool lanes:

1. Search: SearXNG locally, optionally Exa or Tavily for AI-optimized web search.
2. URL fetch and crawl: Jina Reader for cheap/simple fetches; Firecrawl or Tavily Crawl for markdown/RAG ingestion; ScrapingBee for harder JavaScript/proxy cases.
3. Real browser control: Playwright locally first; Browserbase or Apify when production reliability, remote browser sessions, proxies, or scale matter.
4. Video and YouTube: `youtube-transcript-api` or `yt-dlp` for captions; Gemini API for official direct YouTube URL video understanding.

The clean integration path for Open WebUI is an OpenAPI tool server. Open WebUI can also connect to HTTP/SSE MCP servers, but its own docs still say OpenAPI is preferred for most deployments.

## Tool Categories

### Search

SearXNG is already configured in this repo and should remain the default private metasearch engine. It is good for finding candidate pages, not for reliably extracting clean page content or operating sites.

Exa is useful when an agent needs semantic web search plus page contents/highlights. Its docs position it around real-time web retrieval and deeper structured search.

Tavily is similar but more agent/RAG-focused. Tavily Crawl can start from a root URL, follow internal links, and return extracted content, which fits documentation ingestion.

Recommendation:

- Keep SearXNG as the default local search backend.
- Add optional `EXA_API_KEY` or `TAVILY_API_KEY` only if the local search quality is not enough.
- Prefer Tavily for crawl/RAG workflows and Exa for broad semantic discovery.

### URL Fetch and Crawl

Jina Reader is the lowest-friction fetch tool. Prefix a URL with `https://r.jina.ai/` and it returns LLM-friendly text. It has a no-key tier and higher limits with API keys.

Firecrawl is stronger when we want a formal scrape/crawl API that returns markdown, HTML, screenshots, links, JSON extraction, summaries, and other formats. It is a good default paid/cloud option for converting websites into RAG-ready markdown.

ScrapingBee is for difficult websites where JavaScript rendering, waiting for selectors, screenshots, sessions, premium proxies, or stealth proxies matter.

Crawlee is the best open-source library choice when we want to own the crawler code in this repo. It supports JavaScript and Python, handles crawling, proxies, browser use, and queues, and can use Playwright under the hood.

Recommendation:

- Start with Jina Reader for simple `fetch_url`.
- Use Firecrawl for `scrape_url` and `crawl_site` if we want hosted extraction quickly.
- Use Crawlee if we want a self-owned local crawler service.
- Reserve ScrapingBee for hard targets.

### Real Browser Control

Playwright is the local first choice. It supports Chromium, Firefox, and WebKit and is built for testing, scripting, and AI agent workflows. It also has an MCP server, which matters for Claude Desktop and other MCP clients.

Browserbase is a managed browser platform. It supports Playwright, Puppeteer, Selenium, and Stagehand, and provides hosted browser sessions, concurrency, proxies, captcha handling, session replay, and observability. This is better than local Playwright when the goal is production-scale browser agents.

Apify is broader: hosted Actors, marketplace scrapers, browser automation, crawlers, scheduling, proxies, and datasets. It is useful when a target already has an Actor or when we want a managed scraping job rather than our own custom script.

Recommendation:

- Build the first local proof of concept with Playwright.
- Add Browserbase only when local browser sessions become unreliable or need scale/proxies/observability.
- Add Apify for marketplace scrapers and repeatable hosted scrape jobs.

### YouTube and Video

There is no general official YouTube Transcript API for arbitrary public videos. The official YouTube Data API has a `captions.download` endpoint, but it requires authorization and the user must have permission to edit the video. That makes it useful for videos the authenticated user owns or manages, not for arbitrary research across YouTube.

For public YouTube captions, the pragmatic tools are unofficial:

- `youtube-transcript-api`: Python package, no API key, gets manual and auto-generated subtitles when available. It explicitly warns that it uses an undocumented YouTube web-client API and can break.
- `yt-dlp`: can list and write subtitles/auto-subtitles and is useful when we also need video metadata or media download workflows.

Gemini is different: the Gemini API officially supports passing YouTube URLs directly for video understanding. Google documents this as preview and says Gemini processes audio and visual streams, can summarize and answer questions, and can handle public YouTube URLs. Current documented limits include public videos only, free-tier daily YouTube length limits, and up to 10 videos per request for Gemini 2.5+ models.

So the claim is partly correct:

- Gemini is not the only way to get YouTube captions.
- Gemini is the cleanest official API path I found for asking a model to understand a public YouTube video directly from its URL.
- OpenAI can do web search and file/document retrieval, but I did not find an equivalent official OpenAI API feature that accepts a YouTube URL and performs direct YouTube video understanding.

Recommendation:

- Implement `get_youtube_transcript(video_url)` first using `youtube-transcript-api`, with `yt-dlp` fallback.
- Implement `analyze_youtube_video(video_url, prompt)` through Gemini for multimodal video understanding.
- Store the transcript, video metadata, source URL, model output, and timestamped citations where available.
- Treat Gemini video answers as analysis, not ground-truth transcript. Prefer transcript extraction when exact wording matters.

## Open WebUI Integration

Open WebUI supports:

- built-in web search and `fetch_url` when Native/Agentic Mode is enabled;
- Workspace Tools as Python scripts;
- OpenAPI/function-calling tool servers;
- MCP HTTP/SSE servers, with MCPO proxy for stdio MCP servers.

For this repo, the most maintainable integration is:

```text
Open WebUI
  |
  v
local tool server on host.docker.internal:<port>
  |-- /search             -> SearXNG, Exa, Tavily
  |-- /fetch              -> Jina Reader or local fetch/readability
  |-- /scrape             -> Firecrawl, ScrapingBee, Crawlee
  |-- /browser/session    -> Playwright local, later Browserbase
  |-- /youtube/transcript -> youtube-transcript-api, yt-dlp fallback
  `-- /youtube/analyze    -> Gemini API
```

Expose that server with OpenAPI first. Add MCP later if Claude Desktop or other MCP clients need the same tools.

## Proposed Implementation Order

1. Add environment placeholders:
   - `GEMINI_API_KEY`
   - `FIRECRAWL_API_KEY`
   - `TAVILY_API_KEY`
   - `EXA_API_KEY`
   - `SCRAPINGBEE_API_KEY`
   - `BROWSERBASE_API_KEY`

2. Build a minimal local Python or Node tool server:
   - `GET /health`
   - `POST /fetch_url`
   - `POST /youtube_transcript`
   - `POST /youtube_analyze_gemini`

3. Register it in Open WebUI as an OpenAPI tool server.

4. Add Playwright browser control after the fetch/transcript tools work:
   - `open_page`
   - `click`
   - `type`
   - `snapshot`
   - `screenshot`

5. Add hosted providers only where needed:
   - Firecrawl/Tavily for website ingestion
   - ScrapingBee for hard pages
   - Browserbase for durable browser sessions
   - Apify for prebuilt marketplace scrapers

## Safety Notes

Do not give browser tools unrestricted access to logged-in websites by default. Browser actions should require explicit user intent, domain allowlists for recurring jobs, and clear separation between public research and authenticated account operations.

Do not import random Open WebUI community tools without review. Open WebUI warns that tools are Python scripts and can run unsafe code on the host.

Respect site terms, robots.txt where applicable, rate limits, copyright, and private/authenticated content boundaries.

## Sources

- Open WebUI Tools: https://docs.openwebui.com/features/extensibility/plugin/tools/
- Open WebUI MCP: https://docs.openwebui.com/features/extensibility/mcp/
- Gemini video understanding: https://ai.google.dev/gemini-api/docs/video-understanding
- YouTube Data API captions download: https://developers.google.com/youtube/v3/docs/captions/download
- youtube-transcript-api: https://github.com/jdepoix/youtube-transcript-api
- yt-dlp subtitle options: https://github.com/yt-dlp/yt-dlp#subtitle-options
- Playwright: https://playwright.dev/
- Crawlee: https://crawlee.dev/
- Browserbase docs: https://docs.browserbase.com/
- Apify API: https://apify.com/api/
- Firecrawl scrape API: https://firecrawl.mintlify.app/api-reference/endpoint/scrape
- Tavily Crawl: https://help.tavily.com/articles/5815909991-what-is-tavily-crawl-api
- Exa docs: https://docs.exa.ai/
- Jina Reader: https://jina.ai/en-US/reader/
- ScrapingBee docs: https://www.scrapingbee.com/documentation/
