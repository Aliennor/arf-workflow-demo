"""Check gateway authorization, local inference, and Langfuse trace export."""

import base64
import json
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from uuid import uuid4

from ask import MODEL, gateway, request_json, setting


def verify_trace(trace_id, private_marker):
    port = int(setting("ARF_LANGFUSE_PORT", "13200"))
    credentials = f"{setting('ARF_LANGFUSE_PUBLIC_KEY')}:{setting('ARF_LANGFUSE_SECRET_KEY')}"
    auth = "Basic " + base64.b64encode(credentials.encode()).decode("ascii")
    query = urlencode({"traceId": trace_id, "type": "GENERATION", "fields": "basic,model,io"})
    url = f"http://127.0.0.1:{port}/api/public/v2/observations?{query}"
    deadline = time.monotonic() + 150
    while time.monotonic() < deadline:
        result, _ = request_json(url, headers={"Authorization": auth}, timeout=10)
        if result["data"]:
            for observation in result["data"]:
                if private_marker in json.dumps((observation.get("input"), observation.get("output"))):
                    raise RuntimeError("Langfuse stored the test prompt despite content capture being disabled.")
            return
        time.sleep(3)
    raise RuntimeError("Langfuse did not receive the gateway generation trace.")


def main():
    try:
        gateway("models", authenticate=False)
    except HTTPError as error:
        if error.code not in {401, 403}:
            raise
    else:
        raise RuntimeError("The gateway did not require a key.")
    aliases = {model["id"] for model in gateway("models")["data"]}
    if not {MODEL, "arf-embed"} <= aliases:
        raise RuntimeError("The gateway did not expose both the chat and embedding models.")
    trace_id = uuid4().hex
    private_marker = "arf-input-" + uuid4().hex
    completion = gateway("chat/completions", {
        "model": MODEL,
        "messages": [{"role": "user", "content": f"Reply with a greeting. Test reference {private_marker}."}],
        "metadata": {"trace_id": trace_id},
        "max_tokens": 24,
    })
    answer = completion["choices"][0]["message"]["content"]
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("The self-hosted model returned an empty response.")
    verify_trace(trace_id, private_marker)
    print("Verified gateway authentication, model discovery, local inference, and Langfuse trace export.")


if __name__ == "__main__":
    main()
