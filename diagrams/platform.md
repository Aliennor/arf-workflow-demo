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
    CLIENT[Browser or Cline]
    subgraph COMPOSE[Local Docker Compose project]
        WEB[Open WebUI]
        N8N[n8n automation profile]
        GW[LiteLLM gateway]
        RUN[Ollama inference]
        VOL[(Model volume)]
        WEB --> GW
        N8N --> GW
        GW --> RUN
        RUN --- VOL
    end
    CLIENT --> WEB
    CLIENT --> GW
    PY --> GW
```

The Python example performs a small keyword lookup before calling the gateway. The reference deployment has an optional n8n profile. For a full document processing or observability stack, see the linked RAGFlow and Langfuse deployments in the [README](../README.md#extensions).
