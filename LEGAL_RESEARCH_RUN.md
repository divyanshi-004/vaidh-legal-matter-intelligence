# Legal Research Run

## Request

Whether a disputed no-dues certificate prevents a further payment claim.

## Execution

- Actor: `kavya`
- Matter scope: `A`
- Retrieval profile: `plain`
- Top-k: `3`
- Execution mode: `offline_deterministic`
- Live LLM: no
- Retrieval method: `offline_bm25_fallback`
- Tool calls: `3`
- Measured total latency: `1311.35 ms`

## Validated retrieval

The run returned six deduplicated plain/metadata passages for two judgment IDs:

- `sc-2438a5933b0f5db1`
  - `rag_plain:0031`, offsets `52700:54700`
  - `rag_plain:0053`, offsets `90100:92100`
- `sc-d49d61fc4803b680`
  - `rag_plain:0009`, offsets `15300:17300`

All citations in the run passed source chunk, offset, text, source version, and SHA-256 validation.

## Findings

- The retrieved passages are discovery evidence and not verified legal holdings.
- A passage discusses undisputed claims and payment interest.
- A passage discusses a final bill and waiver or extinguishment of further claims.
- No fabricated case number, court, quotation, or holding was added.

## Missing evidence and limitations

- Complete judgment text
- Matter-specific facts
- Verified holdings
- Context for any contrary interpretation
- BM25 is lexical rather than semantic vector retrieval
