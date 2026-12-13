"""Check gateway authorization, alias discovery, and real local inference."""

from urllib.error import HTTPError

from ask import MODEL, complete, gateway


def main():
    try:
        gateway("models", authenticate=False)
    except HTTPError as error:
        if error.code not in {401, 403}:
            raise
    else:
        raise RuntimeError("The gateway did not require a key.")
    aliases = {model["id"] for model in gateway("models")["data"]}
    if MODEL not in aliases:
        raise RuntimeError(f"Missing model alias: {MODEL}")
    answer = complete([{"role": "user", "content": "Reply with a short greeting."}], max_tokens=24)
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("The self-hosted model returned an empty response.")
    print("Verified gateway authentication, model discovery, and local inference.")


if __name__ == "__main__":
    main()
