#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
docker compose up -d --wait ollama
docker compose exec -T ollama ollama pull qwen2.5:0.5b
docker compose exec -T ollama ollama pull nomic-embed-text:v1.5
