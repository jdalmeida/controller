# AI Browser Agent (Azure OpenAI + Streamlit)

Aplicacao web em Streamlit para planejar e executar tarefas de automacao no navegador usando Azure OpenAI e `browser-use`.

## O que o projeto faz

- Recebe uma tarefa em linguagem natural.
- Decompoe a tarefa em passos executaveis no navegador.
- Executa os passos em sequencia com um agente de browser.
- Exibe o progresso e os resultados na interface.

## Requisitos

- Python 3.10+
- Conta no Azure OpenAI com deployment configurado
- Dependencias Python do arquivo `requirements.txt`
- Navegador do Playwright instalado

## Instalacao

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
python -m playwright install
```

## Configuracao

Crie um arquivo `.env` na raiz do projeto com:

```env
AZURE_OPENAI_ENDPOINT=https://seu-recurso.openai.azure.com/
AZURE_OPENAI_API_KEY=sua_chave
AZURE_OPENAI_MODEL=gpt-5
```

Voce tambem pode preencher esses dados diretamente na barra lateral da aplicacao.

## Como executar

```bash
streamlit run app.py
```

Depois, abra a URL exibida pelo Streamlit (normalmente `http://localhost:8501`).

## Fluxo da aplicacao

1. `app.py` coleta a tarefa e credenciais.
2. `project_manager.py` quebra a tarefa em uma lista de passos (JSON).
3. `browser_executor.py` executa cada passo com `browser-use` e Azure OpenAI.
4. A UI mostra logs e resultado de cada etapa.

## Estrutura

- `app.py`: interface Streamlit e orquestracao.
- `project_manager.py`: planejamento/decomposicao da tarefa.
- `browser_executor.py`: execucao das etapas no navegador.
- `verify_setup.py`: script simples para validar imports.
- `requirements.txt`: dependencias do projeto.

## Dicas de troubleshooting

- Erro 400 da Azure OpenAI:
  - Verifique se o nome do deployment em `AZURE_OPENAI_MODEL` esta correto.
  - Confirme se endpoint/chave estao validos.
- Erros de navegador/Playwright:
  - Rode novamente `python -m playwright install`.
- Endpoint sem barra final:
  - O projeto corrige automaticamente em `project_manager.py`.

## Observacoes

- O browser e iniciado com `headless=False`, entao uma janela real sera aberta durante a execucao.
- O estado do navegador e mantido entre passos para permitir fluxo continuo.
