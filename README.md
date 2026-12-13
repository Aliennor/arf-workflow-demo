# ARF · Self-hosted LLM Platform

ARF brings local model serving, a shared inference gateway, document-backed assistants, workflow automation, and tracing together. I helped build and maintain the internal platform on Docker Compose and served a customized Cline coding assistant backed by locally hosted models.

**[Read the case study](https://aliennor.github.io/arf-workflow-demo/)** · **[Architecture diagrams](diagrams/platform.md)** · **[Example request sequence](diagrams/request-sequence.md)**

## Run the public reference stack

Use Docker Engine 24 or newer with Docker Compose 2.26.1 or newer on Linux x86-64 or ARM64, including Docker Desktop. OpenSSL generates the local credentials, and the command-line examples use Python 3. Plan for at least 4 CPU cores, 16 GB of RAM available to Docker, and 50 GB of free disk space for the images, models, and data. The first run downloads images and models. [RAGFlow system requirements](https://ragflow.io/docs/v1.1.0/)

```sh
./scripts/init.sh
./scripts/load-model.sh
docker compose up -d --wait --wait-timeout 480
python3 examples/smoke.py
```

The default startup brings up RAGFlow for document indexing and retrieval, Langfuse for gateway traces, and Open WebUI for chat. The setup script generates credentials in the ignored `.env` file and adds missing values when upgrading an existing checkout. Keep that file for repeat runs and keep the ports on loopback.

- Open **Open WebUI**, create a local account, and select **arf-local**.
- Open **RAGFlow** and sign in as `arf@example.test` with `ARF_RAGFLOW_USER_PASSWORD` from `.env`. The startup job sets up the local chat and embedding models. Create a dataset with **arf-embed**, upload and parse a document, then create a chat using the dataset. [RAGFlow tutorial](https://ragflow.io/docs/v1.1.0/)
- Open **Langfuse** and sign in as `arf@example.test` with `ARF_LANGFUSE_USER_PASSWORD` from `.env`. The **ARF Reference** project receives LiteLLM traces with model and timing metadata. Prompt and response capture defaults to off. [Langfuse initialization](https://langfuse.com/self-hosting/administration/headless-initialization) · [LiteLLM tracing](https://docs.litellm.ai/docs/observability/langfuse_otel_integration)

### Try a request

```sh
python3 examples/ask.py "Explain why it is useful to host a model locally."
python3 examples/ragflow.py --demo
```

The RAGFlow demo creates a temporary dataset, indexes the fictional Workspace Access Guide using local embeddings, retrieves the relevant chunk, and asks the local chat model to answer from it. It then removes the demo dataset. The lightweight keyword example is also available with `examples/ask.py --rag`.

### Service map

| Service | Address | Role |
|---|---|---|
| Open WebUI | [127.0.0.1:13000](http://127.0.0.1:13000) | Browser chat |
| RAGFlow | [127.0.0.1:13100](http://127.0.0.1:13100) | Document ingestion, indexing, retrieval, and chat |
| Langfuse | [127.0.0.1:13200](http://127.0.0.1:13200) | Traces for gateway calls |
| LiteLLM | `http://127.0.0.1:14000/v1` | OpenAI-compatible gateway for clients |
| Ollama | `http://ollama:11434` inside Compose | Qwen2.5 0.5B chat and Nomic text embeddings |
| n8n | `http://127.0.0.1:15678` with the automation profile | Workflow editor |

Set the `ARF_*` port values in `.env` before starting if you need different host ports. The service-to-service addresses stay the same.

## Extensions

- **n8n.** Start it with `docker compose --profile automation up -d`. An HTTP Request node inside n8n can POST to `http://gateway:4000/v1/chat/completions`, using a Header Auth credential with the generated gateway key and model `arf-local`. Use the same JSON fields shown in [the Python example](examples/ask.py). [n8n deployment guide](https://docs.n8n.io/deploy/host-n8n/install-options/install-using-docker-compose.md)
- **Cline.** Use an OpenAI-compatible provider with the gateway URL above and a local key. Choose a tool-capable model for coding sessions. The default `arf-local` alias is intended for the chat and retrieval smoke tests. [Cline provider docs](https://docs.cline.bot/provider-config/openai-compatible)

## How this relates to the original platform

This repo provides a working reference implementation with original configuration and fictional data. The internal platform’s deployment code, network configuration, and operational documentation are in the private ARF repo. See the [architecture diagrams](diagrams/platform.md) for both the conceptual original stack and the public deployment.

## Verify and stop

```sh
docker compose config --quiet
python3 examples/smoke.py
python3 examples/ragflow.py --demo
docker compose --profile automation down
```

The smoke check verifies authentication, model discovery, local inference, and trace delivery to Langfuse. The retrieval demo verifies that RAGFlow can index and retrieve an actual document. The stop command preserves the models, datasets, and traces in Docker volumes.

[Related project: Jobdesk](https://aliennor.github.io/jobdesk/)
