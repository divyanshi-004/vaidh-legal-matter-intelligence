from pathlib import Path

from vaidh.investigation.service import InvestigationService


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"


def test_investigation_returns_plain_and_metadata_source_preserving_evidence():
    service = InvestigationService(DATA)
    brief = service.build_brief("kavya", "A", "no dues certificate payment claim", top_k=3)
    assert brief["actor_id"] == "kavya"
    assert brief["missing_evidence"]
    assert brief["claim_mappings"]
    for item in brief["evidence"]:
        assert item["source_version"] in {"rag_plain", "rag_metadata"}
        assert "text" in item
        assert "source_start" in item
        assert "source_end" in item


def test_supplied_query_examples_work_in_investigation():
    service = InvestigationService(DATA)
    result = service.supplied_query_search(0, "plain", 3)
    assert result["results"]


def test_arbitrary_brief_citations_are_validated():
    service = InvestigationService(DATA)
    brief = service.build_brief(
        "kavya",
        "A",
        "discharge voucher coercion financial pressure",
        top_k=3,
    )
    assert brief["evidence"]
    for item in brief["evidence"]:
        assert item["citation_valid"] is True


def test_mixed_evidence_is_revalidated_after_later_retrieval():
    service = InvestigationService(DATA)
    evidence = service.search(
        "financial difficulty full and final settlement",
        "plain",
        3,
    )
    later = service.search(
        "discharge voucher coercion",
        "metadata",
        3,
    )
    combined = evidence + later
    validated = service.validate_citations(combined)
    assert len(validated) == len(combined)
    assert all(item["citation_valid"] is True for item in validated)
