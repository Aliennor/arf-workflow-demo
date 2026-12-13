"""Configure the local RAGFlow account and run an optional document retrieval demo."""

import argparse
import sys
import time
from uuid import uuid4

from ask import MODEL, ROOT, complete, request_json, setting


EMAIL = "arf@example.test"
INSTANCE = "arf-local"
PROVIDER = "OpenAI-API-Compatible"
EMBEDDING = "arf-embed"


class RagflowError(ValueError):
    pass


class Ragflow:
    def __init__(self, base_url):
        self.api = f"{base_url}/api/v1"
        self.authorization = None

    def call(self, path, data=None, *, method=None, content_type=None, with_headers=False):
        headers = {}
        if self.authorization:
            headers["Authorization"] = self.authorization
        if content_type:
            headers["Content-Type"] = content_type
        result, response_headers = request_json(
            self.api + path, data, headers=headers, method=method,
        )
        if result.get("code") != 0:
            raise RagflowError(f"{method or ('POST' if data is not None else 'GET')} {path}: "
                               f"{result.get('message', 'RAGFlow request failed')}")
        return response_headers if with_headers else result.get("data")

    def configure(self):
        credentials = {"email": EMAIL, "password": setting("ARF_RAGFLOW_USER_PASSWORD")}
        try:
            login = self.call("/auth/login", credentials, with_headers=True)
        except RagflowError:
            login = self.call("/users", {**credentials, "nickname": "ARF Local"}, with_headers=True)
        self.authorization = login["Authorization"]
        if not self.authorization:
            raise RagflowError("RAGFlow did not return an authorization token.")

        self.call("/providers", {"provider_name": PROVIDER}, method="PUT")
        providers = f"/providers/{PROVIDER}/instances"
        instances = self.call(providers)
        if not any(instance["instance_name"] == INSTANCE for instance in instances):
            self.call(providers, {
                "instance_name": INSTANCE,
                "base_url": "http://gateway:4000/v1",
                "api_key": setting("ARF_GATEWAY_KEY"),
                "model_info": [
                    {"model_name": MODEL, "model_type": ["chat"], "max_tokens": 8192},
                    {"model_name": EMBEDDING, "model_type": ["embedding"], "max_tokens": 2048},
                ],
            })
        models = {
            entry["name"]: entry["id"]
            for entry in self.call(f"{providers}/{INSTANCE}/models")
        }
        defaults = self.call("/models/default")["models"]
        for model_type, name in (("chat", MODEL), ("embedding", EMBEDDING)):
            if not any(item["model_type"] == model_type for item in defaults):
                self.call("/models/default", {
                    "model_type": model_type, "model_id": models[name],
                }, method="PATCH")
        return models

    def demo(self, embedding_model):
        document = ROOT / "examples/documents/workspace-access.txt"
        dataset = self.call("/datasets", {
            "name": f"ARF demo {uuid4().hex[:12]}",
            "embedding_model": embedding_model,
            "permission": "me",
            "parse_type": 1,  # RAGFlow's built-in parser mode
            "parser_id": "general",
        })
        dataset_id = dataset["id"]
        dataset_path = f"/datasets/{dataset_id}"
        try:
            boundary = uuid4().hex
            body = (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="file"; filename="{document.name}"\r\n'
                "Content-Type: text/plain\r\n\r\n"
            ).encode() + document.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
            files = self.call(
                f"{dataset_path}/documents", body,
                content_type=f"multipart/form-data; boundary={boundary}",
            )
            document_id = files[0]["id"]
            task = self.call(f"{dataset_path}/documents/parse", {"document_ids": [document_id]})
            if task["success_count"] != 1:
                raise RagflowError("RAGFlow did not schedule the sample document for ingestion.")
            deadline = time.monotonic() + 180
            while time.monotonic() < deadline:
                result = self.call(f"{dataset_path}/documents?id={document_id}")
                record = result["docs"][0]
                status = record["ingestion_status"]
                if status == "COMPLETED" and record["chunk_count"] > 0:
                    break
                if status in {"FAILED", "STOPPED"}:
                    raise RagflowError(f"RAGFlow ingestion ended with status {status}.")
                time.sleep(3)
            else:
                raise RagflowError("Timed out waiting for RAGFlow to index the sample document.")

            question = "Which service should I use to request shared workspace access?"
            retrieved = self.call("/retrieval", {
                "dataset_ids": [dataset_id],
                "question": question,
                "similarity_threshold": 0.0,
                "vector_similarity_weight": 1.0,
            })
            excerpts = "\n".join(chunk["content"] for chunk in retrieved["chunks"])
            if "service catalog" not in excerpts:
                raise RagflowError("RAGFlow did not retrieve the expected source excerpt.")
            answer = complete([{
                "role": "user", "content": f"Answer using the source below.\n\n{excerpts}\n\n{question}",
            }])
            if not answer or not answer.strip():
                raise RagflowError("The gateway returned an empty answer for the retrieved excerpt.")
            print(answer)
            print(f"Verified RAGFlow document ingestion and retrieval from {document.name}.")
        finally:
            self.call("/datasets", {"ids": [dataset_id]}, method="DELETE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Index, retrieve, and remove a fictional sample")
    parser.add_argument("--compose", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        base_url = (
            "http://ragflow" if args.compose else
            f"http://127.0.0.1:{int(setting('ARF_RAGFLOW_PORT', '13100'))}"
        )
        ragflow = Ragflow(base_url)
        models = ragflow.configure()
        print("Configured the local chat and embedding models in RAGFlow.")
        if args.demo:
            ragflow.demo(models[EMBEDDING])
    except (OSError, ValueError, KeyError) as error:
        print(f"RAGFlow setup or demo failed. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
