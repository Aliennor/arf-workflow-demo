# Example request sequence

This sequence follows the public RAGFlow demo when it indexes a fictional document, retrieves an excerpt, and calls the chat model.

```mermaid
sequenceDiagram
    actor User
    participant App as Python example
    participant RAG as RAGFlow
    participant Index as Elasticsearch
    participant Gateway as LiteLLM
    participant Model as Ollama
    participant Trace as Langfuse
    User->>App: Run the document demo
    App->>RAG: Upload and parse the Workspace Access Guide
    RAG->>Gateway: Embed document chunks
    Gateway->>Model: Run the embedding model
    Model-->>Gateway: Document vectors
    Gateway-->>RAG: Return document embeddings
    RAG->>Index: Store chunks and vectors
    App->>RAG: Ask about shared workspace access
    RAG->>Gateway: Embed the question
    Gateway->>Model: Run the embedding model
    Model-->>Gateway: Question vector
    Gateway-->>RAG: Return the query embedding
    RAG->>Index: Search for relevant chunks
    Index-->>RAG: Matching excerpts
    RAG-->>App: Return the indexed source
    App->>Gateway: Send chat request with the excerpt
    Gateway->>Model: Generate an answer
    Model-->>Gateway: Return the answer
    Gateway-->>App: Return the response
    Gateway--)Trace: Export request observations
    App-->>User: Show the answer and source
```
