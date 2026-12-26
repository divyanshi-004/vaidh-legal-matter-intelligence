from pathlib import Path
from typing import Any

from vaidh.data.registry import DataRegistry
from vaidh.permissions.engine import PermissionEngine
from vaidh.retrieval.service import RetrievalService


class InvestigationService:
    def __init__(self, data_dir: str | Path, permissions: PermissionEngine | None = None):
        self.data_dir = Path(data_dir)
        self.registry = DataRegistry(self.data_dir)
        self.retrieval = RetrievalService(self.data_dir)
        self.permissions = permissions or PermissionEngine(self.data_dir / "story" / "characters.json")

    def search(self, question: str, profile_name: str = "plain", top_k: int = 5) -> list[dict[str, Any]]:
        result = self.retrieval.search_arbitrary(question, profile_name, top_k)
        return result["results"]

    def validate_citations(self, evidence: list[dict[str, Any]]) -> list[dict[str, Any]]:
        validated = []
        for item in evidence:
            citation = dict(item)
            profile = self.retrieval.load_profile(item["profile"])
            matching = [
                chunk for chunk in profile.chunks
                if chunk["document_id"] == item["document_id"]
                and chunk["source_version"] == item["source_version"]
                and chunk["chunk_id"] == item["chunk_id"]
            ]
            valid = bool(matching)
            if valid:
                chunk = matching[0]
                valid = (
                    chunk["text"] == item["text"]
                    and chunk["source_start"] == item["source_start"]
                    and chunk["source_end"] == item["source_end"]
                    and chunk["source_text_sha256"] == item["source_text_sha256"]
                )
            citation["citation_valid"] = valid
            citation["validation_status"] = "validated" if valid else "invalid"
            validated.append(citation)
        return validated

    def supplied_query_search(self, query_index: int, profile_name: str = "plain", top_k: int = 5) -> dict[str, Any]:
        return self.retrieval.search_example(profile_name, query_index, top_k)

    def build_brief(
        self,
        actor_id: str,
        matter: str,
        question: str,
        top_k: int = 5,
    ) -> dict[str, Any]:
        if matter not in {"A", "B"}:
            raise ValueError("Matter must be A or B")
        if not self.permissions.can_access_public_research(actor_id):
            raise PermissionError("Actor cannot access public research")
        plain = self.search(question, "plain", top_k)
        metadata = self.search(question, "metadata", top_k)
        evidence = []
        seen: set[tuple[str, int, int, str]] = set()
        for item in plain + metadata:
            key = (
                item["document_id"],
                item["source_start"],
                item["source_end"],
                item["source_version"],
            )
            if key not in seen:
                seen.add(key)
                evidence.append(item)
        evidence = self.validate_citations(evidence)
        return {
            "matter": matter,
            "actor_id": actor_id,
            "question": question,
            "claim_mappings": [{
                "claim": "Research claim extracted from the supplied question",
                "status": "interpretation",
                "evidence": evidence[:top_k],
                "missing_evidence": "Case-specific factual documents and direct fact-checking in the judgment text.",
                "uncertainty": "The available passages are discovery evidence; no legal conclusion is asserted.",
            }],
            "explicit": "Passages below come only from supplied source text; verify holdings against the full judgment.",
            "interpretations": ["Candidate interpretations require lawyer review and are not verified holdings."],
            "inferences": [],
            "missing_evidence": [
                "The supplied question-specific facts",
                "A complete view of any conflicting judgment",
                "Aster/Horizon-specific documents where relevant",
            ],
            "uncertainties": ["No case outcome is assumed."],
            "evidence": evidence,
        }
