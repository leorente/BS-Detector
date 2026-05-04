# Task 13 — REFLECTION.md

**Status:** DONE  
**File:** `docs/REFLECTION.md` (entregável da entrevista)  
**Depende de:** Todas as tasks anteriores

## O que escrever

3 seções, 2–3 parágrafos cada:

### 1. Por que essa decomposição de agentes?
- 5 agentes com responsabilidades não-sobrepostas
- Por que Extrator separado do Verificador
- Por que ConfidenceScorer como camada separada em vez de os agentes já devolverem score
- Por que o Orchestrador usa function calling em vez de sequência hardcoded

### 2. Limitações conhecidas e tradeoffs
- Verificação de citações depende do conhecimento de case law do GPT-4o (não acessa Westlaw/Lexis)
- Footnote citations (7 casos) raramente são todas verificadas
- Privette quote detection ainda inconsistente
- Hallucination rate só cobre fact_checks (citações verificadas por conhecimento externo)
- Temperatura 0 torna outputs determinísticos mas pode reduzir nuance na prosa

### 3. O que faria diferente com mais tempo
- Adicionar tool call para buscar cases em API jurídica real (CourtListener, etc.)
- Paralelizar CitationVerifier e FactChecker (asyncio.gather)
- Few-shot examples no prompt do CitationVerifier com quotes conhecidamente alteradas
- Eval contínua com dataset expandido de MSJs reais
- Cache de verificações de citação para não repetir em runs subsequentes
