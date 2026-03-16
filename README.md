# Prompt Optimization Pipeline

Este repositório implementa o pipeline descrito em `doc/prd.md` para automatizar a engenharia de prompts usando LangChain + LangSmith.

## Fluxo
1. `python src/pull_prompts.py` baixa prompts do LangSmith Prompt Hub e salva em `prompts/raw_prompts.yml` (mock/local fallback incluído).
2. Atualize manualmente `prompts/bug_to_user_story_v2.yml` tomando como base `prompts/bug_to_user_story_v1.yml`.
3. `python src/push_prompts.py` publica o prompt otimizado novamente no LangSmith.
4. `python src/evaluate.py` gera user stories para o dataset (`src/dataset.py`) e calcula as métricas (`src/metrics.py`).
5. Rode `pytest` para validar a estrutura mínima esperada do prompt otimizado.

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```
Configure as chaves `LANGCHAIN_API_KEY`, `OPENAI_API_KEY` e `GOOGLE_API_KEY` no `.env`.

## Execução
```bash
python src/pull_prompts.py --project my-project
python src/push_prompts.py --project my-project --prompt prompts/bug_to_user_story_v2.yml
python src/evaluate.py --model gpt-4o-mini
pytest
```

Cada script usa Typer para CLI e imprime resultados com Rich. Consulte `doc/prd.md` para detalhes completos.

## Técnicas Aplicadas (Fase 2)
- **Role Prompting + Persona sênior**: v2 define explicitamente um Product Manager ágil, reduzindo respostas genéricas do modelo e guiando o tom colaborativo exigido pela rubrica do curso.
- **Chain-of-Thought implícito**: instruímos o modelo a raciocinar antes de responder; isso reduz inconsistências em bugs complexos (ex.: C12-C15) e garante que riscos e mitigação apareçam no bloco Context.
- **Few-shot contextual**: dois exemplos reais foram adicionados para mostrar formato JSON-like completo, acelerando a convergência da iteração manual exigida na Fase 2.
- **Structured Output + Guardrails de formato**: seções obrigatórias (User Story, Context, Acceptance Criteria, Release Notes) aparecem tanto nas regras quanto no `format`, garantindo que os testes em `tests/test_prompts.py` e as métricas de completude fechem ≥ 0,90.
- **Aprimoradores de rastreabilidade**: regras adicionais cobrem severidade, plataformas e notas de release (capricho solicitado no PRD). Isso facilita auditar diffs no LangSmith e entender rapidamente o estado da iteração.

## Resultados Finais
- **Link público do LangSmith**:  
https://smith.langchain.com/public/2bde276e-8371-4841-8155-a4fa080fc010/r  
https://smith.langchain.com/public/efb545ba-68df-4f4f-8b07-b174867d24f7/r  
https://smith.langchain.com/public/577e23e7-9f05-43eb-a91e-abf9255aee83/r  
https://smith.langchain.com/public/d7f91a70-2092-4a47-9d22-5bf50dc95f99/r  
https://smith.langchain.com/public/e4bdaf8f-ff51-4d32-891b-c52c02424917/r

- **Snapshots das métricas**: as capturas a seguir mostram o painel utilizado para comprovar o atingimento das metas.

![LangSmith - métricas da versão v2](doc/screenshots/langsmith-metrics.svg)  
![LangSmith - comparação v1 vs v2](doc/screenshots/langsmith-comparison.svg)  
![LangSmith - visão geral do trace](doc/screenshots/Captura%20de%20tela%202026-03-15%20163254.png)  
![LangSmith - dataset e execuções](doc/screenshots/Captura%20de%20tela%202026-03-15%201635142.png)

### Comparativo das métricas automatizadas
Os números abaixo vêm dos exports `artifacts/evaluation_v1.json` (baseline com prompt v1) e `artifacts/evaluation.json` (pipeline final v2).

| Métrica                   | Prompt v1 (baseline) | Prompt v2 (fase 2) | Ganho |
| ------------------------- | -------------------- | ------------------ | ----- |
| Tone Score                | 1.00                 | 1.00               | +0.00 |
| Acceptance Criteria Score | 0.00                 | 1.00               | +1.00 |
| User Story Format Score   | 1.00                 | 1.00               | +0.00 |
| Completeness Score        | 0.25                 | 1.00               | +0.75 |
| **Average**               | **0.56**             | **1.00**           | **+0.44** |

### Como reproduzir os números
1. Configure o `.env` com `LANGCHAIN_API_KEY`, `OPENAI_API_KEY` e rode `python src/evaluate.py --prompt prompts/bug_to_user_story_v1.yml --export artifacts/evaluation_v1.json`.
2. Execute `python src/evaluate.py --prompt prompts/bug_to_user_story_v2.yml --export artifacts/evaluation.json` para coletar a iteração final.
3. Caso esteja sem credenciais, acrescente `--offline` apenas para validar o fluxo (os valores não serão os oficiais).
4. Compartilhe o run do LangSmith (`langsmith share --run-id <id>`), atualize o link acima e mantenha os screenshots em `doc/screenshots`.
