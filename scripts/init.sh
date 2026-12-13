#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
if [ -e .env ]; then
  printf '%s\n' 'Keeping your existing .env.'
  exit 0
fi
umask 077
set -C
{
  printf 'ARF_GATEWAY_KEY=sk-%s\n' "$(openssl rand -hex 32)"
  printf 'ARF_WEBUI_SECRET=%s\n' "$(openssl rand -hex 32)"
  printf 'ARF_N8N_KEY=%s\n' "$(openssl rand -hex 32)"
  printf 'ARF_API_PORT=14000\nARF_CHAT_PORT=13000\nARF_AUTOMATION_PORT=15678\n'
} > .env
printf '%s\n' 'Created .env with local secrets.'
