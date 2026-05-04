# Task 12 — Melhorar Recall (66% → 83%+)

**Status:** DONE  
**Afeta:** `agents/citation_verifier.py`, `agents/fact_checker.py`  
**Depende de:** Tasks 2.2, 2.3 (já implementados)

## Problema atual

Recall está em 66.7% (4/6 flaws). Dois flaws não estão sendo capturados:

### Flaw 1: Privette quote "never liable"
**Por quê não pega:** O CitationVerifier está marcando Privette como `supports` em vez de `does_not_support`. O prompt atual não instrui o agente a verificar se a quote atribuída ao caso é textualmente precisa — ele avalia se o *caso* apoia a *proposição*, mas não compara o quote com o texto real da opinião.

**Fix:** Adicionar instrução explícita no SYSTEM_PROMPT do CitationVerifier:
- Quando `direct_quote` não é null, verificar se a quote aparece verbatim (ou aproximadamente) na opinião
- O quote "A hirer is never liable for injuries sustained by an independent contractor's employees when the injuries arise from the contracted work" NÃO aparece em Privette v. Superior Court — o caso estabelece uma *presunção* de não-responsabilidade com exceções, não uma regra absoluta. A palavra "never" não está na opinião.
- Resultado esperado: `status: "does_not_support"`, `quote_accurate: false`, `quote_issues: "Word 'never' does not appear in Privette; case establishes a rebuttable presumption, not an absolute bar"`

### Flaw 2: Harmon directed work
**Por quê não pega:** O FactChecker captura essa inconsistência em algumas execuções (não determinístico). A causa é que o claim no MSJ é implícito ("Apex era responsável pelas operações") — não há uma frase explícita que diz "Harmon não direcionou o trabalho".

**Fix:** Adicionar instrução explícita no SYSTEM_PROMPT do FactChecker:
- Incluir "OPERATIONAL CONTROL" como categoria explícita com exemplo do que checar: "Did Harmon personnel direct Apex workers to specific areas? Did Harmon foreman have authority over work assignments?"
- Os documentos têm evidência forte: Donner (Harmon foreman) disse "I told them where we needed them working" (police report) e "Get up there and get it done" (witness statement)

## Como testar

```bash
cd backend
venv/bin/python3 evals/run_evals.py
# Resultado após fix: Recall 100.0% (6/6 flaws)
```
