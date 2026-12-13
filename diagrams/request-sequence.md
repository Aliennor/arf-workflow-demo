# Example request sequence

This sequence follows the public Python sample when it retrieves a fictional document and calls a model.

```mermaid
sequenceDiagram
    actor User
    participant App as Python example
    participant Docs as Sample documents
    participant Gateway as LiteLLM
    participant Model as Ollama
    User->>App: Ask with --rag
    App->>Docs: Match question keywords
    Docs-->>App: Ranked excerpts
    alt Excerpts found
        App->>Gateway: Authenticated chat request with excerpts
        Gateway->>Model: Generate with the local model
        Model-->>Gateway: Model answer
        Gateway-->>App: OpenAI-compatible response
        App-->>User: Answer and retrieved source names
    else No excerpts
        App-->>User: No matching sample document
    end
```
