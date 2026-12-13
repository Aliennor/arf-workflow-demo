#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
umask 077

pending=$(mktemp .env.XXXXXX)
trap 'rm -f "$pending"' EXIT
trap 'exit 1' HUP INT TERM
if [ -f .env ]; then
  cat .env > "$pending"
  printf '\n' >> "$pending"
fi

add_default() {
  if awk -v key="$1" 'index($0, key "=") == 1 { value=substr($0, length(key)+2) }
      END { exit !(value != "" && value != "\042\042" && value != "\047\047") }' "$pending"; then
    return
  fi
  if [ "$#" -eq 3 ]; then
    secret=$(openssl rand -hex 32)
    printf '%s=%s%s\n' "$1" "$2" "$secret" >> "$pending"
  else
    printf '%s=%s\n' "$1" "$2" >> "$pending"
  fi
  changed=1
}

changed=0
add_default ARF_API_PORT 14000
add_default ARF_CHAT_PORT 13000
add_default ARF_AUTOMATION_PORT 15678
add_default ARF_RAGFLOW_PORT 13100
add_default ARF_LANGFUSE_PORT 13200
add_default ARF_LANGFUSE_STORAGE_PORT 13290
add_default ARF_GATEWAY_KEY sk- secret
add_default ARF_LANGFUSE_PUBLIC_KEY pk-lf- secret
add_default ARF_LANGFUSE_SECRET_KEY sk-lf- secret
add_default ARF_RAGFLOW_USER_PASSWORD arf- secret

for key in ARF_WEBUI_SECRET ARF_N8N_KEY \
  ARF_RAGFLOW_SECRET ARF_RAGFLOW_ADMIN_PASSWORD ARF_RAGFLOW_DB_PASSWORD \
  ARF_RAGFLOW_SEARCH_PASSWORD ARF_RAGFLOW_STORAGE_PASSWORD ARF_RAGFLOW_CACHE_PASSWORD \
  ARF_LANGFUSE_USER_PASSWORD ARF_LANGFUSE_SESSION_SECRET ARF_LANGFUSE_DB_PASSWORD \
  ARF_LANGFUSE_SALT ARF_LANGFUSE_ENCRYPTION_KEY ARF_LANGFUSE_CLICKHOUSE_PASSWORD \
  ARF_LANGFUSE_CACHE_PASSWORD ARF_LANGFUSE_STORAGE_PASSWORD; do
  add_default "$key" "" secret
done

if [ "$changed" -eq 1 ]; then
  mv -f "$pending" .env
  printf '%s\n' 'Initialized local settings in .env.'
else
  printf '%s\n' 'Keeping your existing .env.'
fi
