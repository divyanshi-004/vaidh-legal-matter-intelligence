from pathlib import Path

from vaidh.data.registry import DataRegistry


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"


def test_all_eight_resources_load_independently():
    registry = DataRegistry(DATA)
    document_id = registry.list_judgments()[0]["document_id"]
    unit_ids = [unit["unit_id"] for unit in registry.unit_definitions]
    assert unit_ids == [
        "metadata",
        "document_type",
        "ner",
        "citations",
        "rhetorical_roles",
        "extractive_summaries",
        "abstractive_summaries",
        "conclusions",
    ]
    for unit_id in unit_ids:
        record = registry.get_resource(unit_id, document_id)
        assert record["unit_id"] == unit_id
        assert record["document_id"] == document_id
        assert record["source_version"] == "clean_v1"
        assert record["source_text_sha256"]
