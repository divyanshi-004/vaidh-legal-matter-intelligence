from pathlib import Path

import pytest

from vaidh.retrieval.service import RetrievalService


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"


@pytest.mark.parametrize("profile_name", ["plain", "metadata"])
def test_retrieval_profile_shapes(profile_name):
    service = RetrievalService(DATA)
    profile = service.load_profile(profile_name)
    assert profile.embeddings.shape == (3262, 1024)
    assert len(profile.chunks) == 3262
    assert profile.chunks[0]["row_index"] == 0


@pytest.mark.parametrize("profile_name", ["plain", "metadata"])
def test_supplied_query_examples_return_results(profile_name):
    service = RetrievalService(DATA)
    search = service.search_example(profile_name, 0, 5)
    assert search["results"]
    assert search["results"][0]["profile"] == profile_name
    assert search["results"][0]["document_id"]
    assert search["results"][0]["source_version"] in {"rag_plain", "rag_metadata"}


@pytest.mark.parametrize("profile_name", ["plain", "metadata"])
def test_arbitrary_natural_language_query_uses_labelled_bm25(profile_name):
    service = RetrievalService(DATA)
    search = service.search_arbitrary(
        "What evidence concerns coercion when a discharge voucher was signed?",
        profile_name,
        5,
    )
    assert search["method"] == "offline_bm25_fallback"
    assert search["results"]
