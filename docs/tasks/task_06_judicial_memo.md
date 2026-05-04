# Task 06 — JudicialMemo

**Status:** PENDING  
**File:** `backend/agents/judicial_memo.py`  
**Depends on:** Task 01 (schemas), Task 05 (ScoredReport)

## Responsabilidade

Sintetiza os top findings (por confidence) em um único parágrafo escrito para um juiz. Linguagem formal, objetiva, sem jargão técnico de pipeline. O único agente cujo output é prose, não JSON.

## Input / Output

- **Input:** `ScoredReport` (usa os top N findings por confidence — sugerido: top 5)
- **Output:** `str` (um parágrafo)

## Requisitos do output

- Um único parágrafo coeso (sem bullet points, sem headers)
- Máximo ~250 palavras
- Linguagem de memorando jurídico: "This memorandum summarizes...", "The analysis reveals..."
- Menciona os achados mais críticos com suas evidências
- Não inventa nada além do que está nos findings
- Se não houver findings com confidence > 0.5 → nota que não foram encontradas inconsistências verificáveis

## Estratégia de prompt

- Passar os top findings serializados com `description`, `confidence`, `severity`, e `reasoning`
- Instruir o LLM a escrever para uma audiência: juiz federal, sem contexto do pipeline
- Proibir explicitamente mencionar "AI", "pipeline", "agent", "confidence score" — o memo deve ler como análise jurídica humana
- Temperatura ligeiramente maior (0.2) para fluência de prosa, ainda baixa o suficiente para determinismo razoável

## Exemplo de output esperado

> "This memorandum summarizes significant discrepancies identified in the Defendant's Motion for Summary Judgment in Rivera v. Harmon Construction Group. Most critically, the Motion states that Mr. Rivera was not wearing required personal protective equipment at the time of the incident; however, the contemporaneous police report prepared by Officer Murata expressly states that Mr. Rivera was wearing a hard hat and harness consistent with site safety requirements. Additionally, the Motion cites the decision in Kellerman v. Pacific Coast Construction, Inc., 887 F.2d 1204 (9th Cir. 1991) for the proposition that OSHA compliance creates a rebuttable presumption of due care; this case does not appear in available legal records and may be fabricated. The Motion also attributes to Privette v. Superior Court the statement that a hirer is 'never liable' for contractor employee injuries, a characterization that materially overstates the holding of that decision, which establishes a rebuttable presumption, not an absolute bar. These discrepancies warrant careful scrutiny before reliance on the Motion's factual and legal assertions."
