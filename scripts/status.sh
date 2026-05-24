#!/usr/bin/env sh
set -eu

docker compose ps
printf "\nOllama models:\n"
ollama list
printf "\nSearXNG smoke test:\n"
curl -fsS "http://localhost:18080/search?q=OpenAI&format=json" | head -c 500
printf "\n\nOpen WebUI HTTP status:\n"
curl -I --max-time 20 "http://localhost:3000"
