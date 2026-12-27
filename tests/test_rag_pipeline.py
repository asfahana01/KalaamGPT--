import importlib.util
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]


def load_pipeline(
    monkeypatch,
    documents=None,
    embed_error=None,
    retrieval_error=None,
    collection_error=None,
    groq_result=None,
):
    observed = {"embedding_inputs": [], "query": None, "completion_messages": None}

    class FakeEmbedder:
        def embed(self, values):
            observed["embedding_inputs"].extend(values)
            if embed_error:
                raise embed_error
            class Vector:
                def tolist(self):
                    return [0.1, 0.2]

            return [Vector()]

    class FakeCollection:
        def query(self, **kwargs):
            observed["query"] = kwargs
            if retrieval_error:
                raise retrieval_error
            return {"documents": [documents or []]}

    def get_collection(name):
        if collection_error:
            raise collection_error
        return FakeCollection()

    class FakeGroq:
        def __init__(self, api_key):
            assert api_key == "unit-test-key"
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self.create_completion)
            )

        def create_completion(self, **kwargs):
            observed["completion_messages"] = kwargs["messages"]
            if isinstance(groq_result, Exception):
                raise groq_result
            if groq_result is not None:
                return groq_result
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="test answer"))]
            )

    chromadb_stub = types.ModuleType("chromadb")
    chromadb_stub.PersistentClient = lambda **kwargs: SimpleNamespace(
        get_collection=get_collection
    )
    fastembed_stub = types.ModuleType("fastembed")
    fastembed_stub.TextEmbedding = lambda **kwargs: FakeEmbedder()
    groq_stub = types.ModuleType("groq")
    groq_stub.Groq = FakeGroq

    monkeypatch.setenv("GROQ_API_KEY", "unit-test-key")
    monkeypatch.setitem(sys.modules, "chromadb", chromadb_stub)
    monkeypatch.setitem(sys.modules, "fastembed", fastembed_stub)
    monkeypatch.setitem(sys.modules, "groq", groq_stub)

    spec = importlib.util.spec_from_file_location("rag_pipeline_unit", ROOT / "rag_pipeline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, observed


def test_rag_embeds_retrieves_three_chunks_and_generates_from_context(monkeypatch):
    module, observed = load_pipeline(monkeypatch, documents=["source passage A", "source passage B", "source passage C"])

    answer = module.ask_kalam("What is the question?")

    assert answer == "test answer"
    assert observed["embedding_inputs"] == ["What is the question?"]
    assert observed["query"] == {"query_embeddings": [[0.1, 0.2]], "n_results": 3}
    prompt = observed["completion_messages"][0]["content"]
    assert "source passage A" in prompt
    assert "source passage B" in prompt
    assert "source passage C" in prompt
    assert "What is the question?" in prompt


def test_embedding_failure_is_not_silently_ignored(monkeypatch):
    module, _ = load_pipeline(monkeypatch, embed_error=RuntimeError("embedding failed"))
    with pytest.raises(RuntimeError, match="embedding failed"):
        module.ask_kalam("question")


def test_chroma_failure_is_not_silently_ignored(monkeypatch):
    module, _ = load_pipeline(monkeypatch, retrieval_error=RuntimeError("Chroma failed"))
    with pytest.raises(RuntimeError, match="Chroma failed"):
        module.ask_kalam("question")


def test_missing_chroma_collection_fails_during_pipeline_startup(monkeypatch):
    with pytest.raises(KeyError, match="collection missing"):
        load_pipeline(monkeypatch, collection_error=KeyError("collection missing"))


def test_no_retrieved_documents_are_passed_as_empty_context(monkeypatch):
    module, observed = load_pipeline(monkeypatch, documents=[])
    assert module.ask_kalam("question") == "test answer"
    assert "Context from Dr. Kalam's books and speeches:\n\n\nUser's Question" in (
        observed["completion_messages"][0]["content"]
    )


def test_groq_failure_propagates_to_the_route_handler(monkeypatch):
    module, _ = load_pipeline(monkeypatch, groq_result=RuntimeError("provider unavailable"))
    with pytest.raises(RuntimeError, match="provider unavailable"):
        module.ask_kalam("question")


@pytest.mark.parametrize(
    "result",
    [
        SimpleNamespace(choices=[]),
        SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=None))]),
        SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="  "))]),
    ],
)
def test_unexpected_or_empty_groq_response_is_rejected(monkeypatch, result):
    module, _ = load_pipeline(monkeypatch, groq_result=result)
    with pytest.raises(RuntimeError, match="Groq returned"):
        module.ask_kalam("question")
