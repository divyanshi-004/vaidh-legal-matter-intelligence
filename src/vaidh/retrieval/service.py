import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from vaidh.core.exceptions import DataNotFoundError, DataValidationError


@dataclass
class RetrievalProfile:
    name: str
    manifest: dict[str, Any]
    chunks: list[dict[str, Any]]
    embeddings: np.ndarray


class RetrievalService:
    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir).resolve()
        self._profiles: dict[str, RetrievalProfile] = {}

    def load_profile(self, name: str) -> RetrievalProfile:
        if name not in {"plain", "metadata"}:
            raise DataNotFoundError(f"Unknown retrieval profile={name!r}")
        if name in self._profiles:
            return self._profiles[name]

        directory = self.data_dir / "rag" / name
        manifest_path = directory / "manifest.json"
        chunks_path = directory / "chunks.jsonl"
        vectors_path = directory / "embeddings.npy"
        documents_path = directory / "documents.jsonl"
        for path in (manifest_path, chunks_path, vectors_path, documents_path):
            if not path.is_file():
                raise DataNotFoundError(f"Retrieval resource missing: {path}")

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        chunks: list[dict[str, Any]] = []
        with chunks_path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                try:
                    chunks.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise DataValidationError(
                        f"Malformed chunk in {chunks_path} at line {line_number}: {exc.msg}"
                    ) from exc

        vectors = np.load(vectors_path, allow_pickle=False)
        if vectors.ndim != 2:
            raise DataValidationError(f"{vectors_path} must be a 2-D embedding matrix")
        if vectors.shape[0] != len(chunks):
            raise DataValidationError(
                f"Embedding/chunk row mismatch: {vectors.shape[0]} vectors, {len(chunks)} chunks"
            )
        dimension = int(manifest.get("dimension", 1024))
        if vectors.shape[1] != dimension:
            raise DataValidationError(
                f"Embedding dimension mismatch: got {vectors.shape[1]}, expected {dimension}"
            )
        for position, chunk in enumerate(chunks):
            if chunk.get("row_index") != position:
                raise DataValidationError(
                    f"Chunk row_index mismatch at position {position}: {chunk.get('row_index')}"
                )
            if chunk.get("source_version") not in {"rag_plain", "rag_metadata"}:
                raise DataValidationError(
                    f"Invalid retrieval source_version in chunk row {position}"
                )

        profile = RetrievalProfile(name=name, manifest=manifest, chunks=chunks, embeddings=vectors)
        self._profiles[name] = profile
        return profile

    @staticmethod
    def cosine_search(profile: RetrievalProfile, query: np.ndarray, top_k: int = 5) -> list[dict[str, Any]]:
        if top_k < 1:
            raise ValueError("top_k must be greater than zero")
        if query.shape != (profile.embeddings.shape[1],):
            raise DataValidationError(
                f"Query dimension mismatch: got {query.shape}, expected {(profile.embeddings.shape[1],)}"
            )
        query_norm = float(np.linalg.norm(query))
        if query_norm == 0:
            raise DataValidationError("Query embedding has zero norm")
        vector_norms = np.linalg.norm(profile.embeddings, axis=1)
        safe_norms = np.where(vector_norms == 0, 1.0, vector_norms)
        scores = (profile.embeddings @ (query / query_norm)) / safe_norms
        count = min(top_k, len(profile.chunks))
        indices = np.argsort(-scores, kind="stable")[:count]
        results = []
        for index in indices:
            chunk = profile.chunks[int(index)]
            results.append({
                "profile": profile.name,
                "document_id": chunk["document_id"],
                "source_version": chunk["source_version"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "source_start": chunk["source_start"],
                "source_end": chunk["source_end"],
                "source_text_sha256": chunk["source_text_sha256"],
                "score": float(scores[int(index)]),
            })
        return results

    def search_example(self, profile_name: str, query_index: int, top_k: int = 5) -> dict[str, Any]:
        profile = self.load_profile(profile_name)
        query_path = self.data_dir / "rag" / "query_examples.jsonl"
        vectors_path = self.data_dir / "rag" / "query_embeddings.npy"
        if not query_path.is_file() or not vectors_path.is_file():
            raise DataNotFoundError("Supplied query examples or query embeddings are missing")

        queries = [json.loads(line) for line in query_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        vectors = np.load(vectors_path, allow_pickle=False)
        if query_index < 0 or query_index >= len(queries):
            raise DataNotFoundError(f"Query index {query_index} is outside the supplied query examples")
        if vectors.shape != (len(queries), profile.embeddings.shape[1]):
            raise DataValidationError(
                f"Query embedding matrix mismatch: got {vectors.shape}, expected ({len(queries)}, {profile.embeddings.shape[1]})"
            )
        return {
            "query": queries[query_index],
            "results": self.cosine_search(profile, vectors[query_index], top_k),
        }

    def query_examples(self) -> list[dict[str, Any]]:
        path = self.data_dir / "rag" / "query_examples.jsonl"
        if not path.is_file():
            raise DataNotFoundError("Supplied query_examples.jsonl is missing")
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def search_arbitrary(self, question: str, profile_name: str = "plain", top_k: int = 5) -> dict[str, Any]:
        profile = self.load_profile(profile_name)
        terms = [term for term in re.findall(r"[a-zA-Z0-9]+", question.lower()) if len(term) >= 3]
        if not terms:
            return {"query": question, "profile": profile_name, "method": "offline_bm25_fallback", "results": []}

        document_count = len(profile.chunks)
        df: dict[str, int] = {}
        tokenized: list[list[str]] = []
        for chunk in profile.chunks:
            tokens = re.findall(r"[a-zA-Z0-9]+", chunk["text"].lower())
            tokenized.append(tokens)
            for term in set(tokens):
                df[term] = df.get(term, 0) + 1

        avg_length = sum(len(tokens) for tokens in tokenized) / max(document_count, 1)
        scored: list[tuple[float, int]] = []
        for index, tokens in enumerate(tokenized):
            length = len(tokens)
            frequencies: dict[str, int] = {}
            for term in tokens:
                frequencies[term] = frequencies.get(term, 0) + 1
            score = 0.0
            for term in terms:
                frequency = frequencies.get(term, 0)
                if not frequency:
                    continue
                idf = math.log(1.0 + (document_count - df.get(term, 0) + 0.5) / (df.get(term, 0) + 0.5))
                score += idf * (frequency * 2.2) / (frequency + 1.2 * (0.25 + 0.75 * length / max(avg_length, 1)))
            if score:
                scored.append((score, index))

        scored.sort(key=lambda item: item[0], reverse=True)
        results = []
        for score, index in scored[:top_k]:
            chunk = profile.chunks[index]
            results.append({
                "profile": profile_name,
                "document_id": chunk["document_id"],
                "source_version": chunk["source_version"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "source_start": chunk["source_start"],
                "source_end": chunk["source_end"],
                "source_text_sha256": chunk["source_text_sha256"],
                "score": float(score),
                "method": "offline_bm25_fallback",
            })
        return {
            "query": question,
            "profile": profile_name,
            "method": "offline_bm25_fallback",
            "results": results,
        }
