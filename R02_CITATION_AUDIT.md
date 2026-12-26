# R02 Full-Context Citation Audit

## Existing result status

The existing R02 full-context result remains **NOT PASS** for citation aggregation.

The original aggregate field was `citation_valid: false`, but it did not indicate missing IDs, invalid offsets or hash mismatches.

## Source validation

Nine retrieved evidence items were checked against the plain and metadata retrieval profiles:

- Invalid item count: 0
- Source ID mismatches: 0
- Chunk mismatches: 0
- Text mismatches: 0
- Offset mismatches: 0
- SHA-256 mismatches: 0

The source evidence items themselves resolve to genuine dataset records and exact profile passages.

## Root cause

The application revalidated only the first evidence item after later retrieval tasks had added more items. It used:

`if evidence and "citation_valid" not in evidence[0]`

This left later items unmarked and caused an aggregate `all(...)` check to fail.

The implementation now always calls `validate_citations` before final synthesis and evidence output.

## Live follow-up

Two new R02 live request configurations were executed after the correction:

- `input_messages_only`: citation PASS
- `instructions_field`: citation PASS

The original R02 full-context result is preserved as incomplete evidence rather than relabeled PASS.
