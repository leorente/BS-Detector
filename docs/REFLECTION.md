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

## 4. Personal Considerations on Development

During the development of this project for the interview challenge, I made some conscious decisions based on my current knowledge and the time constraints available. Here are my reflections on the choices made:

### Not Using Orchestration Libraries like Argo or Similar

I chose not to use external frameworks like Argo Workflows or other agent orchestration libraries to maintain simplicity and focus on the core of the challenge. With limited time, implementing a custom solution using OpenAI function calling allowed:

- **Rapid Implementation**: Avoided the learning curve of a new library, allowing focus on agent logic and concept validation.
- **Full Control**: Orchestration via LLM (using OpenAI tools) provided flexibility to add intermediate validations and retries without external dependencies.
- **Portability**: The code remains pure Python with minimal dependencies, facilitating sharing and execution in different environments.

If there were more time, a library like Argo could be considered for scalability, but for an interview challenge, the current approach demonstrates competence in prompt engineering and agent architecture.

### Resolution of Critical Points

#### Memory and Agent State
- **Data Passing**: I used Pydantic models to structure communication between agents, ensuring data is passed in a typed and validated manner. This avoids "raw strings" and facilitates debugging.
- **State in Orchestrator**: The Pipeline maintains internal state (_citations, _verifications, etc.) to accumulate results, allowing subsequent agents to access previous outputs without reprocessing.
- **Persistence**: Structured JSON logs facilitate auditing and debugging, serving as "memory" of the pipeline for later analyses.

#### Agent Invocation
- **OpenAI Function Calling**: Each agent is exposed as a "tool" in the orchestrator prompt, allowing dynamic invocation based on LLM reasoning.
- **Quality Validation**: After each call, the orchestrator evaluates whether the result meets minimum criteria (e.g., number of citations found), allowing retries or error flags.
- **Flexible Sequencing**: Although the sequence is predictable, the design allows non-linear workflows, such as re-executing agents if results are insufficient.

#### Applied Knowledge
- **Prompt Engineering**: I invested time in detailed prompts with examples and clear rules for each agent, reducing hallucinations and improving accuracy.
- **Eval Harness**: Created from scratch with custom metrics (recall, precision, hallucination), demonstrating skill in evaluating AI systems.
- **Modular Architecture**: Clear separation between agents facilitates maintenance and extension, a pattern I apply in real projects.

These decisions reflect a balance between demonstrating advanced technical skills and delivering a functional solution within the challenge deadline. The project serves as a solid proof of concept, with clear space for future improvements. 
