import json
from pathlib import Path
from threading import RLock
from typing import Any

from vaidh.core.exceptions import DataNotFoundError, DataValidationError


class DataRegistry:
    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir).resolve()
        self._cache: dict[Path, dict[str, dict[str, Any]]] = {}
        self._lock = RLock()
        self._units = self._load_json(self.data_dir / "units" / "manifest.json")

    def _load_json(self, path: Path) -> Any:
        if not path.is_file():
            raise DataNotFoundError(f"Required supplied file is missing: {path}")
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise DataValidationError(f"Invalid JSON in {path}: line {exc.lineno}: {exc.msg}") from exc

    def _load_jsonl(self, relative_path: str) -> dict[str, dict[str, Any]]:
        path = self.data_dir / relative_path
        with self._lock:
            if path in self._cache:
                return self._cache[path]
            if not path.is_file():
                raise DataNotFoundError(f"Required supplied JSONL file is missing: {path}")
            records: dict[str, dict[str, Any]] = {}
            try:
                with path.open("r", encoding="utf-8") as handle:
                    for line_number, line in enumerate(handle, 1):
                        if not line.strip():
                            continue
                        try:
                            record = json.loads(line)
                        except json.JSONDecodeError as exc:
                            raise DataValidationError(
                                f"Malformed record in {path} at line {line_number}: {exc.msg}"
                            ) from exc
                        document_id = record.get("document_id")
                        if not isinstance(document_id, str) or not document_id:
                            raise DataValidationError(
                                f"Missing or invalid document_id in {path} at line {line_number}"
                            )
                        if document_id in records:
                            raise DataValidationError(
                                f"Duplicate document_id {document_id!r} in {path}"
                            )
                        records[document_id] = record
            except UnicodeDecodeError as exc:
                raise DataValidationError(f"Supplied file is not valid UTF-8: {path}") from exc
            self._cache[path] = records
            return records

    def list_judgments(self) -> list[dict[str, Any]]:
        return list(self._load_jsonl("documents/judgments.jsonl").values())

    def get_judgment(self, document_id: str) -> dict[str, Any]:
        records = self._load_jsonl("documents/judgments.jsonl")
        if document_id not in records:
            raise DataNotFoundError(f"No judgment found for document_id={document_id!r}")
        return records[document_id]

    def get_sentences(self, document_id: str) -> dict[str, Any]:
        records = self._load_jsonl("documents/sentences.jsonl")
        if document_id not in records:
            raise DataNotFoundError(f"No sentence record found for document_id={document_id!r}")
        return records[document_id]

    def get_source_mapping(self, document_id: str) -> dict[str, Any]:
        records = self._load_jsonl("documents/source_mapping.jsonl")
        if document_id not in records:
            raise DataNotFoundError(f"No source mapping found for document_id={document_id!r}")
        return records[document_id]

    @property
    def unit_definitions(self) -> list[dict[str, Any]]:
        units = self._units.get("units")
        if not isinstance(units, list):
            raise DataValidationError("units/manifest.json has no valid units list")
        return units

    def get_resource(self, unit_id: str, document_id: str) -> dict[str, Any]:
        definition = next(
            (unit for unit in self.unit_definitions if unit.get("unit_id") == unit_id),
            None,
        )
        if definition is None:
            raise DataNotFoundError(f"Unknown annotation unit_id={unit_id!r}")

        if not self._load_jsonl("documents/judgments.jsonl").get(document_id):
            raise DataNotFoundError(f"No judgment found for document_id={document_id!r}")

        source_file = definition.get("source_file")
        if not isinstance(source_file, str):
            raise DataValidationError(f"Unit {unit_id!r} has no valid source_file")
        records = self._load_jsonl(source_file)
        record = records.get(document_id)
        if record is None:
            raise DataNotFoundError(
                f"No {unit_id!r} record found for document_id={document_id!r}"
            )
        return {
            "unit_id": unit_id,
            "document_id": document_id,
            "source_version": record.get("source_version"),
            "source_text_sha256": record.get("source_text_sha256"),
            "annotation_status": record.get("annotation_status"),
            "data": record.get("data"),
        }
