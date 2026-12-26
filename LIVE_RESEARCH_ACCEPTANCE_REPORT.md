# Live Research Acceptance Report

## Canonical live workflow result

The evidence file previously contained substituted or paraphrased R01-R03 text. Those entries have been replaced with independently executed runs using the exact canonical questions from `research/questions.jsonl`.

| Case | Status | API/model | Actor and matter | Permissions | Planning/orchestration/synthesis | Retrieval | Citation verification |
|---|---|---|---|---|---|---|---|
| R01 | **PASS** | Live, `gpt-6-luna` | `kavya`, Matter A | Public and Matter A allowed | Pass | Dynamic plain/metadata plan; BM25 fallback | 10/10; all exact text/offset/SHA records and judgment IDs verified |
| R02 | **PASS** | Live, `gpt-6-luna` | `arjun`, Matter A | Public and Matter A allowed | Pass | Dynamic plain/metadata plan; BM25 fallback | 10/10; all exact text/offset/SHA records and judgment IDs verified |
| R03 | **PASS** | Live, `gpt-6-luna` | `nisha`, Matter A | Public and Matter A allowed | Pass | Dynamic plain/metadata plan; BM25 fallback | 10/10; all exact text/offset/SHA records and judgment IDs verified |
| Arbitrary | **PASS** | Live, `gpt-6-luna` | `kavya`, Matter A | Public and Matter A allowed | Pass | Dynamic plain/metadata plan; BM25 fallback | Verified against the permitted dataset |

## Canonical request details

### R01

- Exact question: `Investigate the proposition that a no-dues certificate always ends any further payment claim. Start with the saved Kalathia lead if useful, follow relevant authorities available in the library, test a competing interpretation and identify what evidence would matter in Aster’s dispute.`
- Planning request ID: `resp_027271cd2b52af18006b2c16b306d087d0a841079e35bd3fd3`
- Synthesis request ID: `resp_091f0deae797cf48006b2c16c5d06887d0bfb132ac1d664685`
- Usage: 5504 input, 3624 output, 9128 total tokens
- Planning latency: 10147.83 ms; synthesis: 11157.51 ms; total: 30549.49 ms
- Estimated cost: `$0.00236240`
- Verified source IDs: `sc-2a265e44ec2ea1e3`, `sc-72640f65edb3c317`, `sc-ab2a746e4d3deaf9`, `sc-c3a5bc2ef42ce65e`

### R02

- Exact question: `A draft argues that financial difficulty necessarily invalidates every full-and-final settlement. Investigate whether the supplied judgments support that rule. Compare the factual situations and identify what remains to be established before using them for this matter.`
- Planning request ID: `resp_03fdcd3015f1126b006b2c16d0d52487d08d2cf7d9ad203372`
- Synthesis request ID: `resp_094f1083cf5e927d006b2c16e0050087d09f52d68f83fec48d`
- Usage: 5593 input, 2690 output, 8283 total tokens
- Planning latency: 6507.85 ms; synthesis: 10627.37 ms; total: 26036.94 ms
- Estimated cost: `$0.00190430`
- Verified source IDs: `sc-45e5c37cca63743f`, `sc-46177ea269acd6e5`, `sc-ab2a746e4d3deaf9`, `sc-abaf0e20b5b849c1`, `sc-d49d61fc4803b680`, `sc-d6fd1552c4194125`

### R03

- Exact question: `Review the certificate investigation after the corrected response and meeting. What changed, what remains disputed, and which missing evidence could change the investigation? Propose the next enquiries, distinguish party assertions from established facts, and identify actions that are not yet authorised.`
- Planning request ID: `resp_0798d1ee128a7b55006b2c16eaaa7c87d08d4045575a3fc44a`
- Synthesis request ID: `resp_0c132c838badd4ee006b2c16fabae087d0a3b0eddfb8a0f197`
- Usage: 5493 input, 2286 output, 7779 total tokens
- Planning latency: 7391.17 ms; synthesis: 6943.58 ms; total: 22988.11 ms
- Estimated cost: `$0.00169230`
- Verified source IDs: `sc-02cb57b113ddae02`, `sc-169e9596b5d8ba4a`, `sc-1cb9c27fb7eb900f`, `sc-26a337c9b53ca89f`, `sc-45e5c37cca63743f`, `sc-b054af6aaabcea54`, `sc-cfa7f5bb44d427fb`, `sc-cfcdca7344c4dff1`

## Arbitrary status

- Status: **PASS**
- Planning request ID: `resp_0e9e1efa4e47074f006b2c151c584c87d0bf51fd2cdaa3b45a`
- Synthesis request ID: `resp_0eb01a89d012d3d2006b2c1529f95c87d0854cca43dd2b046a`
- Usage: 5584 input, 1840 output, 7424 total tokens
- Planning latency: 6429.02 ms; synthesis: 9335.03 ms; total: 23761.01 ms
- Estimated cost: `$0.00147840`

## Retrieval explanation

The application uses lexical BM25 for arbitrary and live research questions because `rag/encoder.json` identifies BAAI/bge-m3 at revision `5617a9f61b028005a4858fdac845db406aefb181`, while `weights_included` is false. Arbitrary text is therefore not compared against the existing 1024-dimensional document vectors: the installed compatible encoder is not available and mixing it with the saved vector space would be invalid.

The plain and metadata profiles contain saved document embeddings, but the live research path uses the permitted BM25 fallback for arbitrary natural-language text. This is explicitly labelled `offline_bm25_fallback` and is not described as dense or hybrid RAG. The model dynamically selected both plain and metadata tasks in its plan.

## Evidence

Sanitized evidence is recorded in `validation_evidence/live_research_acceptance.json`. It contains request IDs, returned model identifiers, usage, latency, permissions, plans, tool traces, synthesis text, and candidate-source verification. Secrets and environment values are not included.
