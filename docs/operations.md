# Operations

## Start

```sh
cd /Users/danielmadden/Documents/Programming/local-ai-workstation
docker compose up -d
```

Then open:

```text
http://localhost:3000
```

## Stop

```sh
docker compose down
```

This stops containers but keeps Open WebUI's Docker volume.

## Update Images

```sh
docker compose pull
docker compose up -d
```

## Check Status

```sh
./scripts/status.sh
```

Manual checks:

```sh
docker compose ps
ollama list
curl -I http://localhost:3000
curl "http://localhost:18080/search?q=OpenAI&format=json"
```

## Pull More Ollama Models

```sh
ollama pull MODEL_NAME
```

Examples:

```sh
ollama pull llama3.3
ollama pull deepseek-r1
ollama pull nomic-embed-text
```

Before pulling a model, check whether it is actually available in Ollama's library and whether the quantization fits your machine.

## Remove A Model

```sh
ollama rm MODEL_NAME
```

## Troubleshooting

### Open WebUI cannot see Ollama models

Check Ollama:

```sh
curl http://localhost:11434/api/tags
```

Check from inside the Open WebUI container:

```sh
docker exec local-open-webui sh -lc 'python -c "import urllib.request; print(urllib.request.urlopen(\"http://host.docker.internal:11434/api/tags\", timeout=10).read()[:500])"'
```

If the second command fails, Docker cannot reach the host Ollama service.

### Web search returns nothing

Check SearXNG directly:

```sh
curl "http://localhost:18080/search?q=OpenAI&format=json"
```

Check from inside the Open WebUI container:

```sh
docker exec local-open-webui sh -lc 'python -c "import urllib.request; print(urllib.request.urlopen(\"http://searxng:8080/search?q=OpenAI&format=json\", timeout=15).read()[:500])"'
```

### Port already in use

Find the process:

```sh
lsof -nP -iTCP:3000 -sTCP:LISTEN
lsof -nP -iTCP:18080 -sTCP:LISTEN
```

Change the host-side port in `docker-compose.yml` if needed.

### Docker image pull looks stuck

Docker sometimes buffers pull progress. Check from another terminal:

```sh
docker system df
docker images | grep -E 'open-webui|searxng'
```

### Open WebUI asks for login

That is expected. The first user you create becomes the admin.
