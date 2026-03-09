# Prompt Optimization Pipeline

Este repositório implementa o pipeline descrito em doc/prd.md para automatizar a engenharia de prompts usando LangChain + LangSmith.

## Fluxo
1. python src/pull_prompts.py baixa prompts do LangSmith Prompt Hub e salva em prompts/raw_prompts.yml (mock/local fallback incluído).
2. Atualize manualmente prompts/bug_to_user_story_v2.yml tomando como base prompts/bug_to_user_story_v1.yml.
3. python src/push_prompts.py publica o prompt otimizado novamente no LangSmith.
4. python src/evaluate.py gera user stories para o dataset (src/dataset.py) e calcula as métricas (src/metrics.py).
5. Rode pytest para validar a estrutura mínima esperada do prompt otimizado.

## Setup
`ash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
`
Configure as chaves LANGCHAIN_API_KEY, OPENAI_API_KEY e GOOGLE_API_KEY no .env.

## Execução
`ash
python src/pull_prompts.py --project my-project
python src/push_prompts.py --project my-project --prompt prompts/bug_to_user_story_v2.yml
python src/evaluate.py --model gpt-4o-mini
pytest
`

Cada script usa Typer para CLI e imprime resultados com Rich. Consulte doc/prd.md para detalhes completos.
