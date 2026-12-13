# ARF platform architecture

## Original platform overview

Conceptual view of the internal stack, with component roles and no environment-specific endpoints.

```mermaid
flowchart LR
    UI[Open WebUI]
    IDE[Custom Cline client]
    RAG[RAGFlow document workflows]
    FLOW[n8n automation]
    GW[LiteLLM gateway]
    MODELS[Self-hosted models]
    TRACE[Langfuse tracing]
    UI --> GW
    IDE --> GW
    RAG --> GW
    FLOW --> GW
    GW --> MODELS
    GW -. model traces .-> TRACE
    RAG -. retrieval traces .-> TRACE
```

## Public reference deployment

```mermaid
flowchart LR
    PY[Python examples]
    BROWSER[Browser]
    IDE[Cline]
    subgraph COMPOSE[Local Docker Compose project]
        WEB[Open WebUI]
        RAG[RAGFlow]
        RAGDATA[(Elasticsearch, MySQL, S3, Kvrocks, NATS)]
        TRACE[Langfuse web and worker]
        TRACEDATA[(ClickHouse, PostgreSQL, S3, Redis)]
        N8N[n8n automation profile]
        GW[LiteLLM gateway]
        RUN[Ollama chat and embeddings]
        VOL[(Model volume)]
        WEB --> GW
        RAG --> GW
        RAG --> RAGDATA
        N8N --> GW
        GW --> RUN
        GW -. local OTLP traces .-> TRACE
        TRACE --> TRACEDATA
        RUN --- VOL
    end
    BROWSER --> WEB
    BROWSER --> RAG
    BROWSER --> TRACE
    IDE --> GW
    PY --> RAG
    PY --> GW
```

RAGFlow uses the gateway for chat and embeddings. LiteLLM sends OpenTelemetry observations to the local Langfuse project. The default stack starts both services and their databases. The [README](../README.md) lists the available entry points and the optional n8n profile.
