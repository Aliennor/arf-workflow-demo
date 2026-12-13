# ARF · Self-hosted LLM Platform

ARF brings local model serving, a shared inference gateway, document-backed assistants, workflow automation, and tracing together. I helped build and maintain the internal platform on Docker Compose and served a customized Cline coding assistant backed by locally hosted models.

**[Read the case study](https://aliennor.github.io/arf-workflow-demo/)** · **[Architecture diagrams](diagrams/platform.md)** · **[Example request sequence](diagrams/request-sequence.md)**

## Run the public reference stack

Prerequisites are Docker with Compose, OpenSSL, and Python 3 for the command-line examples. Image and model downloads require internet access. The service ports bind to loopback, and the demonstration uses a small model suitable for testing the stack on a CPU.

```sh
./scripts/init.sh
./scripts/load-model.sh
docker compose up -d --wait
python3 examples/smoke.py
```

Open [Open WebUI on port 13000](http://127.0.0.1:13000), create your local administrator account, and choose **arf-local**. The first generation can take longer while Ollama loads the model. The setup script generates local secrets in the ignored `.env` file. Keep that file for repeat runs so existing sessions and credentials continue to work.

### Try a request

```sh
python3 examples/ask.py "Explain why it is useful to host a model locally."
python3 examples/ask.py --rag "How do I request access to a shared workspace?"
```

The retrieval example ranks the fictional text files by keyword overlap and prints the sources it sent to the model. It illustrates the request path with a small sample corpus. The small default model is chosen for setup speed.

### Service map

| Service | Address | Role |
|---|---|---|
| Open WebUI | `http://127.0.0.1:13000` | Browser chat |
| LiteLLM | `http://127.0.0.1:14000/v1` | OpenAI-compatible gateway for clients |
| Ollama | `http://ollama:11434` inside Compose | Local inference with Qwen2.5 0.5B |
| n8n | `http://127.0.0.1:15678` with the automation profile | Workflow editor |

Set the `ARF_*` port values in `.env` before starting if you need different host ports. The service-to-service addresses stay the same.

## Extensions

- **n8n.** Start it with `docker compose --profile automation up -d`. An HTTP Request node inside n8n can POST to `http://gateway:4000/v1/chat/completions`, using a Header Auth credential with the generated gateway key and model `arf-local`. Use the same JSON fields shown in [the Python example](examples/ask.py). [n8n deployment guide](https://docs.n8n.io/deploy/host-n8n/install-options/install-using-docker-compose.md)
- **Cline.** Use an OpenAI-compatible provider with the gateway URL above and a local key. Choose a tool-capable model for coding sessions. The default `arf-local` alias is intended for the chat and retrieval smoke tests. [Cline provider docs](https://docs.cline.bot/provider-config/openai-compatible)
- **RAGFlow.** The original platform used RAGFlow for document-backed assistants. For document ingestion and indexing, start a separate RAGFlow deployment and configure a model URL reachable from that deployment. A service name such as `gateway` is scoped to the current Compose network. [RAGFlow deployment and configuration](https://ragflow.net/docs/configurations)
- **Langfuse.** The original platform used Langfuse for tracing. Run Langfuse separately and configure the LiteLLM OpenTelemetry integration with your self-hosted endpoint and project keys. The base Compose stack leaves trace export disabled. [Langfuse deployment](https://langfuse.com/self-hosting/deployment/docker-compose) · [LiteLLM tracing integration](https://docs.litellm.ai/docs/observability/langfuse_otel_integration)

## How this relates to the original platform

This repo provides a working reference implementation with original configuration and fictional data. The internal platform’s deployment code, network configuration, and operational documentation are in the private ARF repo. See the [architecture diagrams](diagrams/platform.md) for both the conceptual original stack and the public deployment.

## Verify and stop

```sh
docker compose config --quiet
python3 examples/smoke.py
docker compose --profile automation down
```

The smoke check verifies that an anonymous request is denied, the gateway lists the model alias with a valid key, and the local model returns a response. The stop command preserves model and application volumes.

[Related project: Jobdesk](https://aliennor.github.io/jobdesk/)
