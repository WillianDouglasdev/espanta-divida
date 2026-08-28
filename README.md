# EspantaDívida

Aplicação web demonstrativa de diagnóstico financeiro que transforma registros financeiros em métricas, diagnóstico, alertas e projeções.

O EspantaDívida é um projeto de estudo e portfólio. Ele não deve ser usado como ferramenta financeira real nem como aconselhamento financeiro profissional.

## Sobre o Projeto

Muitas ferramentas financeiras param na listagem de receitas e despesas. O EspantaDívida explora uma proposta diferente: usar esses registros para explicar a situação financeira atual, destacar riscos, indicar uma etapa de recuperação e projetar objetivos simples.

A demo trabalha com dados fictícios e mostra como um backend determinístico pode transformar movimentações, dívidas e metas em uma leitura mais clara da vida financeira.

## Principais Funcionalidades

- Resumo Executivo com risco principal, próxima ação, margem disponível e projeção destacada.
- Jornada de Recuperação com quatro estágios: Crítico, Estabilização, Controle e Recuperação.
- Diagnóstico financeiro explicável, com razões visíveis para o resultado.
- Radar Financeiro com alertas deterministicamente gerados.
- Histórico mensal de renda, despesas e margem.
- Resumo de despesas por categoria.
- Projeções simples para dívidas, meta de economia e compra planejada.
- Operações básicas para movimentações, dívidas e objetivos.
- Exportação CSV das movimentações.
- IA explicativa opcional, com fallback determinístico.

## Como o Sistema Funciona

```text
Dados
-> Métricas
-> Diagnóstico
-> Radar
-> Projeções
-> Dashboard
-> IA explicativa opcional
```

Python é a fonte de verdade do sistema. As métricas, o diagnóstico, o Radar Financeiro, as severidades e as projeções são calculados por regras determinísticas no backend.

A IA, quando configurada, apenas transforma resultados já calculados em uma explicação textual curta.

## Arquitetura

O backend segue uma organização simples:

```text
routes -> schemas -> services -> analytics -> banco
```

- `routes`: endpoints FastAPI e respostas HTTP.
- `schemas`: validação e contratos com Pydantic.
- `services`: acesso aos dados, integração Supabase, CSV e explicação por IA.
- `analytics`: métricas, diagnóstico, Radar, histórico e projeções.
- `supabase`: schema e seed PostgreSQL.
- `frontend`: landing page e demo estática em HTML, CSS e JavaScript.

## Stack

- Python
- FastAPI
- Pydantic
- PostgreSQL
- Supabase
- HTML
- CSS
- JavaScript
- Bootstrap 5
- Chart.js
- pytest
- Vercel

## Testes

O projeto possui mais de 100 testes automatizados cobrindo:

- API;
- validações;
- modo demo local;
- integração Supabase mockada;
- métricas financeiras;
- diagnóstico;
- Radar Financeiro;
- projeções;
- histórico mensal;
- explicação por IA e fallback;
- exportação CSV;
- configuração de publicação.

Para executar:

```powershell
pytest -q
python -m pip check
```

## IA Responsável

A camada de IA é opcional e fica somente no backend.

A IA não:

- calcula métricas;
- define estágio financeiro;
- cria diagnóstico;
- altera severidades;
- cria alertas;
- recalcula projeções;
- grava dados no banco.

Quando ativa, ela recebe um contexto estruturado com resultados já calculados pelo Python e retorna uma explicação curta em linguagem natural. Se a IA estiver desativada, sem chave ou indisponível, a API retorna uma explicação determinística.

## Desenvolvimento e Uso de IA

O EspantaDívida foi desenvolvido como projeto de estudo e portfólio. Ferramentas de IA, incluindo OpenAI Codex e Google Gemini, foram utilizadas como apoio durante o desenvolvimento para revisão de código, ampliação de testes, pesquisa de abordagens e discussão de decisões de implementação.

A definição do problema, escopo do MVP, arquitetura, regras de negócio, critérios do diagnóstico financeiro e decisões de produto foram conduzidos e validados durante o desenvolvimento.

O uso de IA também faz parte do estudo proposto pelo projeto: explorar como modelos generativos podem auxiliar na explicação de informações financeiras sem substituir cálculos e regras determinísticas.

## Executando Localmente

No Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn api.main:app --reload
```

API local:

```text
http://127.0.0.1:8000
```

Documentação interativa:

```text
http://127.0.0.1:8000/docs
```

Frontend com Live Server:

```text
http://127.0.0.1:5500/frontend/app.html
```

Sem Supabase configurado, a API usa dados demonstrativos locais em memória.

## Variáveis de Ambiente

Crie um `.env` local a partir de `.env.example` quando necessário. Nunca versione credenciais reais.

```text
APP_ENV
API_ALLOWED_ORIGINS
SUPABASE_URL
SUPABASE_KEY
SUPABASE_ANON_KEY
AI_ENABLED
AI_API_KEY
AI_BASE_URL
AI_MODEL
```

`SUPABASE_ANON_KEY` é aceito por compatibilidade, mas `SUPABASE_KEY` é o nome principal usado no projeto.

## Supabase

O schema inicial está em `supabase/schema.sql` e o seed demonstrativo está em `supabase/seed.sql`.

Modos de execução:

- sem `SUPABASE_URL` e `SUPABASE_KEY`: usa dados locais em memória;
- com `SUPABASE_URL` e `SUPABASE_KEY`: usa banco remoto.

O reset da demo só funciona no modo local sem Supabase. Em ambiente remoto, ele retorna erro e não apaga dados do banco.

## Publicação

O projeto está preparado para publicação simples no Vercel:

- `/` serve a landing page;
- `/app` serve a demo;
- rotas como `/demo`, `/profiles`, `/transactions`, `/debts` e `/health` são direcionadas ao FastAPI;
- arquivos estáticos ficam em `frontend/`.

Antes de publicar, configure as variáveis de ambiente no Vercel e execute o schema/seed no Supabase, se quiser persistência no banco remoto.

## API

A API FastAPI expõe documentação interativa em:

```text
/docs
```

Rotas representativas:

- `GET /health`
- `GET /demo/dashboard`
- `POST /demo/explanation`
- `GET /profiles/{profile_id}/transactions`
- `GET /profiles/{profile_id}/transactions.csv`
- `PUT /profiles/{profile_id}/savings-goal`
- `PUT /profiles/{profile_id}/purchase-goal`

## Screenshots

Seção reservada para imagens da demo publicada.

## Limitações

- É uma demo de portfólio.
- Não possui autenticação.
- Não integra contas bancárias.
- Não possui importação automática de extratos.
- As projeções são simplificadas.
- Não considera juros complexos, renegociação, parcelamentos reais ou inflação.
- Não constitui aconselhamento financeiro.
- Em ambiente serverless sem Supabase, a memória local pode ser reiniciada entre chamadas.
