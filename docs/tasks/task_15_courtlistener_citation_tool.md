# Task 15 — CourtListener Citation Verification Tool

**Status:** PENDING  
**Priority:** High  
**Afeta:** `backend/agents/citation_verifier.py`, `backend/models/schemas.py`, novo módulo `backend/tools/courtlistener.py`  
**Depende de:** Task 14 recomendada, mas pode ser feita antes

## Por que fazer

O README pede verificar se a autoridade citada realmente apoia a proposição e se quotes diretas estão corretas. Hoje o `CitationVerifier` depende do conhecimento interno do modelo, sem Westlaw/Lexis/CourtListener. Isso é uma limitação honesta, mas a melhoria mais forte é conectar uma fonte jurídica externa.

CourtListener oferece APIs de case law, search, opinions e citation lookup/verification. Isso permite checar existência do caso e procurar quote no texto da opinião antes de pedir análise jurídica ao LLM.

## O que implementar

1. Adicionar configuração:
   - `.env.example`: `COURTLISTENER_API_TOKEN=`
   - `.env`: opcional, sem exigir para rodar a demo

2. Criar `backend/tools/courtlistener.py`:
   - `search_case(case_name: str, citation_string: str) -> CourtListenerCase | None`
   - `fetch_opinion_text(cluster_or_opinion_id: str) -> str | None`
   - `quote_in_opinion(quote: str, opinion_text: str) -> bool`
   - Timeouts curtos e fallback limpo se API falhar

3. Atualizar schemas se útil:
   - Campo opcional em `CitationVerification`:
     - `external_source: Optional[str]`
     - `external_url: Optional[str]`
     - `external_quote_match: Optional[bool]`

4. Atualizar `CitationVerifier`:
   - Primeiro tenta CourtListener
   - Se encontra caso e texto:
     - Verifica existência
     - Procura quote direta
     - Passa trecho relevante para o LLM julgar suporte da proposição
   - Se CourtListener não encontra ou falha:
     - Usa fluxo atual com `could_not_verify`/`likely_fabricated` com cautela

## Critérios de aceite

- Projeto continua rodando sem token CourtListener
- Com token, Privette quote é verificado contra texto externo
- Finding inclui indicação de fonte externa quando usada
- Falha de rede/API não derruba o pipeline
- Eval continua runnable por um comando

## Como testar

```bash
docker compose exec backend python evals/run_evals.py
tail -f backend/logs/pipeline.log
```

## Observação

Essa task melhora a defensabilidade jurídica, mas pode aumentar latência e dependência de rede. Manter fallback é obrigatório para preservar a experiência da prova.

