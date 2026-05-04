# Reflection

## 1. Why This Agent Decomposition?

The pipeline is split into agents with non-overlapping responsibilities because each stage requires a different kind of judgment. `CitationExtractor` performs a structural task: finding citations, direct quotes, and propositions in the motion. `CitationVerifier` performs a legal task: deciding whether the authority exists, whether it supports the cited proposition, and whether quoted language is textually accurate. Keeping those roles separate prevents legal interpretation failures from suppressing citation recall, and it makes extraction quality easier to evaluate independently from verification quality.

`FactChecker` is isolated because it works against a closed corpus of case documents, while citation verification depends on external legal knowledge unless a legal search tool is available. `ConfidenceScorer` is a separate layer on purpose: the primary agents say what they found, and the scorer normalizes those findings into comparable confidence and severity. This avoids mixing discovery with prioritization when the final report needs to rank issues of different types.

The orchestrator uses OpenAI function calling instead of a hardcoded sequence because the challenge asked for a multi-agent pipeline and because function calls make the flow more auditable. The LLM orchestrator receives tool-specific quality criteria, calls specialized agents, and can detect when a result looks shallow or incomplete. The practical sequence is still predictable, but the design leaves room for retries, intermediate validation, and less linear workflows.

## 2. Known Limitations and Tradeoffs

The largest limitation is that citation verification currently depends on the model's case-law knowledge unless an external legal authority source is connected. That is enough to demonstrate the architecture, but it is not equivalent to Westlaw, Lexis, Shepardizing, or checking the official opinion text. The pipeline should therefore be treated as triage support, not a final legal conclusion.

Footnote citations are also fragile: dense citation blocks tend to have lower recall, and the verifier may not evaluate every case with equal depth. Privette illustrates another important tradeoff. A case may exist and broadly support a doctrine, while a direct quote or absolute framing still distorts the law. Prompts must explicitly distinguish proposition support from quote accuracy.

The evaluation harness is intentionally small. Hallucination rate is strongest for `fact_checks`, because those findings can be judged against a closed set of documents. Citations require a reliable external legal source. Temperature 0 improves repeatability, but it does not eliminate variation when the task depends on latent legal knowledge.

## 3. What I Would Do Differently With More Time

The first upgrade would be a real legal research tool, such as CourtListener or a similar API, to fetch case text and verify citations against primary sources. That would allow the system to check reporter metadata, court, page, direct quotes, and subsequent treatment with much higher confidence. I would also add citation-verification caching to avoid repeated expensive lookups and reduce run-to-run variance.

In the pipeline, I would parallelize `CitationVerifier` and `FactChecker` with `asyncio.gather`, since both depend on the initial extraction/loading stage but not on each other. That would reduce latency without changing the public agent contracts. I would also expand the eval set with more real or synthetic motions, including valid citations, fabricated citations, altered quotes, and facts contradicted by support documents.

Finally, I would add few-shot examples to `CitationVerifier`, especially examples where the case exists and the general doctrine is similar but the quoted language is altered. Short examples of "real case, similar doctrine, false categorical quote" would reduce false supports like the initial Privette result. With external legal sources, parallel execution, and continuous eval gates, the project would move from a strong proof of concept toward a more defensible review tool.

