---
name: prompt-optimizer-executor
description: Execute the LangChain/LangSmith prompt optimization pipeline end-to-end (env setup, pull, manual refactor, push, evaluate, pytest). Use whenever the user wants to run or rerun the CLI workflow in this repo, gather metrics ≥0.9, or needs troubleshooting for these scripts.
---

# Prompt Optimization Executor
Runbook to configurar ambiente, executar scripts e validar resultados do pipeline descrito em doc/prd.md.

## Pré-requisitos
- Python 3.9+ disponível no PATH.
- Acesso à pasta do projeto Desafio2.
- Opcional, mas recomendado: variáveis LANGCHAIN_API_KEY, LANGCHAIN_PROJECT, OPENAI_API_KEY, GOOGLE_API_KEY válidas.

## Estrutura esperada
`
.env / .env.example
requirements.txt
prompts/
  bug_to_user_story_v1.yml
  bug_to_user_story_v2.yml
src/
  pull_prompts.py, push_prompts.py, evaluate.py, dataset.py, metrics.py, utils.py
tests/
  test_prompts.py
`
Se algum item faltar, interrompa e informe o usuário para reconstruir com o PRD.

## Fluxo rápido
1. **Preparar ambiente virtual e dependências**
   `powershell
   python -m venv venv
   venv\\Scripts\\activate
   pip install -r requirements.txt
   cp .env.example .env
   # preencher chaves no .env se for usar LangSmith/LLMs reais
   `
2. **Pull de prompts** (usa API quando há credenciais, senão fallback local):
   `powershell
   python src/pull_prompts.py --project prompt-optimization
   `
   Output esperado: prompts/raw_prompts.yml listado na tabela do console.
3. **Refino manual**: edite prompts/bug_to_user_story_v2.yml garantindo conformidade com o formato.
4. **Push para LangSmith ou export local**
   `powershell
   python src/push_prompts.py --project prompt-optimization --namespace bug_to_user_story
   `
   - Sucesso online: log verde confirmando Prompt <project>/<name> pushed.
   - Sem credenciais: arquivo prompts/<name>.export.yml é salvo; entregue ao usuário.
5. **Avaliação automática**
   `powershell
   python src/evaluate.py --model gpt-4o-mini --provider openai --offline False
   `
   Use --offline True quando não houver chaves. Resultado: tabela Rich e rtifacts/evaluation.json com métricas por bug.
6. **Verificação de métricas**
   - Cada execução deve render Tone, Acceptance Criteria, User Story Format, Completeness ≥ 0.9.
   - Média geral ≥ 0.9. Se falhar, retorne ao passo 3, ajuste prompt e repita avaliação.
7. **Testes automatizados**
   `powershell
   python -m pytest
   `
   Todos os testes em 	ests/test_prompts.py precisam passar antes da entrega.

## Checklist antes de finalizar
- [ ] Dependências instaladas sem erros.
- [ ] .env preenchido (ou documentado se em modo offline).
- [ ] python src/pull_prompts.py executado com sucesso.
- [ ] Prompt otimizado revisado e salvo.
- [ ] python src/push_prompts.py executado (ou export local entregue).
- [ ] python src/evaluate.py gerou métricas ≥ 0.9 e rtifacts/evaluation.json arquivado.
- [ ] python -m pytest passou.
- [ ] Logs ou artefatos relevantes compartilhados com o usuário (paths + métricas).

## Troubleshooting
- **ModuleNotFoundError: pytest**: faltam dependências → ver passo 1, reinstalar equirements.txt.
- **Sem credenciais LangSmith/LLM**: execute com --offline True; lembre-se de destacar que métricas são simuladas.
- **Erros de permissão em push**: confirme LANGCHAIN_API_KEY e LANGCHAIN_PROJECT; se persistir, entregue export local.
- **Média < 0.9**: inspecione rtifacts/evaluation.json, identifique métricas baixas por bug e ajuste seções do prompt (especialmente Acceptance Criteria numeradas e User Story format).

## Formato de status ao usuário
Sempre responda listando:
- Comandos executados (ordem, status)
- Caminho dos artefatos gerados
- Métricas agregadas (média e menores scores)
- Próximos passos sugeridos (por ex., "editar prompt" ou "rodar novamente")

Seguir esta sequência garante execução reproduzível da aplicação.
