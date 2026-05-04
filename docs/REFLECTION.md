# BS Detector Reflection

## 1. Por que essa decomposição de agentes?

O pipeline foi dividido em agentes com responsabilidades não-sobrepostas porque cada etapa exige um tipo diferente de julgamento. O `CitationExtractor` faz uma tarefa estrutural: encontrar citações, quotes diretas e proposições no MSJ. O `CitationVerifier`, por outro lado, faz uma tarefa jurídica: avaliar existência, suporte doutrinário e precisão textual. Separar esses dois papéis evita que uma falha de interpretação jurídica impeça a captura ampla das citações e torna mais fácil testar recall de extração separadamente da qualidade de verificação.

O `FactChecker` fica isolado porque trabalha contra um corpus fechado de documentos do caso, enquanto o verificador de citações depende de conhecimento jurídico externo do modelo. O `ConfidenceScorer` também é uma camada separada de propósito: os agentes primários dizem o que encontraram, e o scorer normaliza esses achados em severidade e confiança comparáveis. Isso reduz a mistura entre descoberta e priorização, especialmente quando o relatório final precisa ordenar problemas de naturezas diferentes.

O orquestrador usa function calling em vez de uma sequência hardcoded porque a entrevista pedia um pipeline multi-agente, mas também porque isso torna o fluxo mais auditável. O LLM orquestrador recebe critérios de suficiência por ferramenta, chama agentes especializados e pode notar quando um resultado parece suspeitamente raso. A sequência prática ainda tende a ser previsível, mas o desenho deixa espaço para retry, validação intermediária e evolução para fluxos menos lineares.

## 2. Limitações conhecidas e tradeoffs

A maior limitação é que a verificação de citações depende do conhecimento de case law do GPT-4o, sem acesso real a Westlaw, Lexis ou outro banco jurídico autoritativo. Isso é suficiente para demonstrar o padrão arquitetural, mas não é o mesmo que Shepardizar ou consultar o texto oficial de uma opinião. Por isso, o pipeline deve tratar resultados como sinais de triagem, não como conclusão jurídica final.

As citações em footnotes também são um ponto frágil: blocos densos com muitos casos tendem a ter recall menor, e o verificador raramente avalia todas com a mesma profundidade. O caso Privette mostra outro tradeoff importante. Mesmo quando o caso existe e a doutrina geral é familiar, a detecção de quote fabricada pode ser inconsistente se o prompt não for explícito sobre precisão textual e linguagem categórica como "never liable".

O harness de avaliação também é deliberadamente pequeno. O hallucination rate hoje cobre principalmente `fact_checks`, porque esses achados podem ser julgados contra documentos fechados do caso. Já citações exigem fonte externa confiável. A temperatura 0 ajuda na repetibilidade dos outputs, mas pode reduzir nuance na prosa do memo e ainda não elimina variação quando a tarefa depende de conhecimento jurídico latente.

## 3. O que faria diferente com mais tempo

O primeiro upgrade seria adicionar uma tool real de pesquisa jurídica, como CourtListener ou uma API equivalente, para buscar o texto dos casos e verificar citações por fonte primária. Isso permitiria checar reporter, tribunal, página, quote direta e tratamento posterior com muito mais confiança. Também adicionaria cache de verificações de citação para evitar repetir buscas caras e reduzir variação entre runs.

No fluxo do pipeline, eu paralelizaria `CitationVerifier` e `FactChecker` com `asyncio.gather`, já que ambos dependem da extração/carregamento inicial, mas não um do outro. Isso reduziria latência sem mudar a superfície dos agentes. Também expandiria o eval para um conjunto maior de MSJs reais ou sintéticos com ground truth mais granular, incluindo citações verdadeiras, citações fabricadas, quotes alteradas e fatos contraditos por documentos.

Por fim, eu colocaria few-shot examples no prompt do `CitationVerifier`, especialmente com quotes conhecidamente alteradas. Exemplos curtos de "caso existe, doutrina parecida, mas quote categórica é falsa" ajudariam a reduzir falsos supports como o Privette. Com fonte jurídica externa, paralelismo e eval contínua, o projeto sairia de uma prova de conceito promissora para uma ferramenta de revisão mais defensável.
