from pathlib import Path

import pytest

from vaidh.core.exceptions import DataNotFoundError
from vaidh.data.registry import DataRegistry


DATA = Path(__file__).resolve().parents[2] / "VAIDH_Agentic_AI_Data_230"


def test_dataset_indexes_and_judgment_lookup():
    registry = DataRegistry(DATA)
    judgments = registry.list_judgments()
    assert len(judgments) == 230
    assert registry.get_judgment(judgments[0]["document_id"])["document_id"] == judgments[0]["document_id"]


def test_missing_document_is_controlled_error():
    registry = DataRegistry(DATA)
    with pytest.raises(DataNotFoundError, match="No judgment"):
        registry.get_judgment("not-a-real-document")
