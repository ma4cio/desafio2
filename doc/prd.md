# PRD --- Prompt Optimization Pipeline com LangChain + LangSmith

## 1. Visão Geral

Este projeto implementa um pipeline automatizado para:

1.  Extrair prompts de baixa qualidade do LangSmith Prompt Hub
2.  Refatorar e otimizar esses prompts com técnicas avançadas de Prompt
    Engineering
3.  Publicar os prompts otimizados novamente no LangSmith
4.  Avaliar automaticamente a qualidade dos prompts utilizando métricas
    customizadas
5.  Iterar até atingir pontuação mínima ≥ 0.9 em todas as métricas

O objetivo é construir um sistema reproduzível que permita engenharia
sistemática de prompts baseada em avaliação quantitativa.

------------------------------------------------------------------------

## 2. Problema

Prompts iniciais publicados no Prompt Hub possuem baixa qualidade e
produzem resultados inconsistentes.

Problemas observados: - Falta de instruções claras - Ausência de
estrutura - Nenhum exemplo de entrada/saída - Nenhuma estratégia de
raciocínio - Baixa qualidade nas User Stories geradas

Isso gera: - User stories incompletas - Critérios de aceitação mal
definidos - Falta de consistência de formato

------------------------------------------------------------------------

## 3. Objetivo do Sistema

Criar um pipeline que: - Automatize pull → refactor → push →
evaluation - Utilize LLMs para otimizar prompts - Execute avaliação
automatizada baseada em métricas - Garanta qualidade mínima ≥ 0.9

------------------------------------------------------------------------

## 4. Escopo

### Incluído

-   Pull de prompts do LangSmith
-   Otimização manual assistida
-   Push para Prompt Hub
-   Avaliação automática
-   Métricas customizadas
-   Dataset de bugs para teste
-   Testes automatizados

### Fora de Escopo

-   UI web
-   banco de dados persistente
-   deploy em cloud

Sistema será executado via CLI.

------------------------------------------------------------------------

## 5. Usuários

### Prompt Engineer

Responsável por: - refatorar prompts - iterar melhorias - analisar
métricas - publicar versões otimizadas

------------------------------------------------------------------------

## 6. Arquitetura

LangSmith Prompt Hub │ │ pull ▼ pull_prompts.py │ ▼
prompts/raw_prompts.yml │ │ refatoração manual ▼
prompts/bug_to_user_story_v2.yml │ │ push ▼ push_prompts.py │ ▼
LangSmith Prompt Hub │ │ evaluate ▼ evaluate.py │ ▼ metrics.py │ ▼
Resultados ≥ 0.9

------------------------------------------------------------------------

## 7. Stack Tecnológica

### Linguagem

Python 3.9+

### Framework principal

LangChain

### Plataforma de avaliação

LangSmith

### LLM Providers

OpenAI (gpt-4o-mini para geração, gpt-4o para avaliação)\
Google Gemini (gemini-2.5-flash)

------------------------------------------------------------------------

## 8. Estrutura do Projeto

desafio-prompt-engineer/ ├── .env.example ├── requirements.txt ├──
README.md │ ├── prompts/ │ ├── bug_to_user_story_v1.yml │ └──
bug_to_user_story_v2.yml │ ├── src/ │ ├── pull_prompts.py │ ├──
push_prompts.py │ ├── evaluate.py │ ├── metrics.py │ ├── dataset.py │
└── utils.py │ ├── tests/ │ └── test_prompts.py

------------------------------------------------------------------------

## 9. Fluxo do Sistema

1.  Pull do prompt do LangSmith
2.  Refatoração manual com técnicas de Prompt Engineering
3.  Push da nova versão
4.  Avaliação automática com dataset
5.  Iteração até atingir ≥0.9

------------------------------------------------------------------------

## 10. Estrutura Esperada do Prompt YAML

``` yaml
name: bug_to_user_story_v2

metadata:
  techniques:
    - few-shot
    - chain-of-thought
    - role-prompting

system_prompt: |
  You are a senior Product Manager specialized in Agile.
  Your task is to convert bug reports into structured user stories.

rules:
  - Always generate a user story
  - Always generate acceptance criteria

examples:
  - input: |
      Bug: login button does not work on Safari
    output: |
      User Story:
      As a user...
```

------------------------------------------------------------------------

## 11. Push dos Prompts

Script responsável: src/push_prompts.py

Publicação no LangSmith com nome:

{username}/bug_to_user_story_v2

------------------------------------------------------------------------

## 12. Avaliação Automática

Script: src/evaluate.py

Dataset: src/dataset.py

Contém 15 exemplos de bugs: - 5 simples - 7 médios - 3 complexos

------------------------------------------------------------------------

## 13. Métricas

Implementadas em src/metrics.py

-   Tone Score
-   Acceptance Criteria Score
-   User Story Format Score
-   Completeness Score

------------------------------------------------------------------------

## 14. Critério de Aprovação

Todas as métricas ≥ 0.9

-   Tone Score ≥ 0.9
-   Acceptance Criteria Score ≥ 0.9
-   User Story Format Score ≥ 0.9
-   Completeness Score ≥ 0.9

Média também ≥ 0.9

------------------------------------------------------------------------

## 15. Iteração

Fluxo esperado: 1. Rodar avaliação 2. Analisar métricas baixas 3.
Ajustar prompt 4. Publicar nova versão 5. Reavaliar

Iterações esperadas: 3 a 5

------------------------------------------------------------------------

## 16. Testes Automatizados

Arquivo: tests/test_prompts.py

Testes obrigatórios:

-   test_prompt_has_system_prompt
-   test_prompt_has_role_definition
-   test_prompt_mentions_format
-   test_prompt_has_few_shot_examples
-   test_prompt_no_todos
-   test_minimum_techniques

------------------------------------------------------------------------

## 17. Variáveis de Ambiente

Arquivo .env

LANGCHAIN_API_KEY= LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=prompt-optimization

OPENAI_API_KEY= GOOGLE_API_KEY=

------------------------------------------------------------------------

## 18. Ordem de Execução

Criar ambiente virtual

python -m venv venv

Ativar

source venv/bin/activate ou venv`\Scripts`{=tex}`\activate`{=tex}

Instalar dependências

pip install -r requirements.txt

Executar pull

python src/pull_prompts.py

Editar prompt

prompts/bug_to_user_story_v2.yml

Push

python src/push_prompts.py

Avaliar

python src/evaluate.py

Executar testes

pytest tests/test_prompts.py

------------------------------------------------------------------------

## 19. Resultados Esperados

Prompt otimizado deve atingir:

Helpfulness ≥ 0.9\
Correctness ≥ 0.9\
F1 Score ≥ 0.9\
Clarity ≥ 0.9\
Precision ≥ 0.9

------------------------------------------------------------------------

## 20. Evidências no LangSmith

Deve conter:

-   dataset ≥ 20 exemplos
-   execuções do prompt v1
-   execuções do prompt v2
-   tracing detalhado

------------------------------------------------------------------------

## 21. Entregáveis

Repositório público contendo:

-   código completo
-   prompt otimizado
-   testes automatizados
-   documentação do processo
-   links do LangSmith

------------------------------------------------------------------------

## 22. Métrica de Sucesso

Projeto considerado completo quando todas as métricas ≥ 0.9.
