# ARF · Self-hosted LLM Platform

ARF is an internal platform that gives teams access to locally hosted language models. It brings together model serving, a shared inference gateway, document-backed assistants, workflow automation, and tracing.

**[Read the public case study](https://aliennor.github.io/arf-workflow-demo/)**

## What the platform supports

| Capability | Components |
|---|---|
| Model access | Locally hosted model endpoints and the LiteLLM gateway |
| User tools | Open WebUI for chat and a customized Cline extension for coding assistance |
| Document-backed assistants | RAGFlow for retrieval-augmented generation |
| Workflow integration | n8n for connecting model calls and application steps |
| Operations | Langfuse for tracing and Docker Compose for service deployment |

## Contribution

As a DevOps and MLOps engineer, I helped build and maintain the internal AI stack on Docker Compose. I built and served a customized Cline extension backed by local models. The stack also supported document-backed assistants and workflow automation.

## Public edition

This repository contains the portfolio case study. The diagram is conceptual. The example request and its trace are illustrative. The private platform repository contains the deployment code and operational documentation.

Open `docs/index.html` to view the case study locally.

[Related project: Jobdesk](https://aliennor.github.io/jobdesk/)
