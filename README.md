# 📊 Multi-Agent DeFi Intelligence System

Um sistema avançado de inteligência DeFi alimentado por múltiplos agentes de IA que analisam dados on-chain, detectam riscos, identificam anomalias e geram insights automaticamente.

## 🎯 Visão Geral

Este sistema utiliza **LangGraph** para orquestrar 6 agentes de IA independentes:

1. **Query Agent**: Coleta dados on-chain (Dune) + mercado (CoinGecko)
2. **Risk Agent**: Detecta riscos e movimentos suspeitos
3. **Anomaly Agent**: Identifica padrões anormais nos dados
4. **Report Agent**: Gera relatórios em linguagem natural
5. **Visualization Agent**: Cria gráficos Plotly interativos
6. **PDF Export**: Exporta análise completa para PDF

## 📑 Índice de Conteúdos

- [Visão Geral](#-visão-geral)
- [Stack Tecnológica](#-stack-tecnológica)
- [Quick Start](#-quick-start)
- [Instalação Completa](#-instalação-completa)
- [Configuração OpenAI](#-configuração-openai)
- [Fontes de Dados](#-fontes-de-dados)
- [Guia de Uso](#-guia-de-uso)
- [Arquitetura do Projeto](#-arquitetura-do-projeto)
- [Como os Agentes Funcionam](#-como-os-agentes-funcionam)
- [Desenvolvimento](#-desenvolvimento)
- [Recomendações para Uso com LLM](#-recomendações-para-uso-com-llm)
- [Troubleshooting](#-troubleshooting)

## 📋 Stack Tecnológica

| Camada | Tecnologia |
|--------|-----------|
| **Orquestração** | LangGraph |
| **LLM Framework** | LangChain |
| **Interface** | Streamlit |
| **Banco Local** | DuckDB |
| **Dados Blockchain** | Dune Analytics API |
| **Dados Mercado** | CoinGecko API |
| **Visualização** | Plotly |
| **Processamento** | Pandas + NumPy |
| **Observabilidade** | LangSmith |
| **LLM Provider** | OpenAI (GPT-4o) |

---

## 🚀 Quick Start (5 Minutos)

### Pré-requisitos
- Python 3.11+
- pip (gerenciador de pacotes)
- Chaves de API: Dune Analytics (obrigatório) e OpenAI (obrigatório)

### 1. Obter Chaves de API

**Dune Analytics:**
1. Acesse https://dune.com
2. Crie uma conta gratuita
3. Vá para Settings → API Keys
4. Copie sua API Key

**OpenAI:**
1. Acesse https://platform.openai.com
2. Crie uma conta
3. Vá para API Keys
4. Gere uma nova API Key

**CoinGecko (Opcional):**
- API pública, não requer chave (funciona sem)

### 2. Clonar ou Download

```bash
git clone <seu_repositorio>
cd multi_agent_defi
```

### 3. Criar Ambiente Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 4. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 5. Configurar Variáveis de Ambiente

```bash
cp .env.example .env
```

Edite `.env` com suas chaves:
```
DUNE_API_KEY=sua_chave_dune_aqui
OPENAI_API_KEY=sk-proj-sua-chave-openai-aqui
COINGECKO_API_KEY=sua_chave_coingecko_aqui

USE_LLM=true
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=defi-intelligence-system
```

### 6. Criar Diretórios de Storage

```bash
# Windows
mkdir storage\duckdb
mkdir storage\parquet

# Linux/macOS
mkdir -p storage/duckdb storage/parquet
```

### 7. Executar

**Interface Web (Recomendado):**
```bash
streamlit run app/streamlit_app.py
```

A aplicação abrirá em `http://localhost:8501`

**Linha de Comando:**
```bash
python main.py "Qual é o risco em Uniswap?" uniswap
```

## 📁 Estrutura do Projeto (Real)

```
multi_agent_defi/
├── agents/                          # Agentes especializados (LangGraph nodes)
│   ├── __init__.py
│   ├── orchestrator.py              # Orquestrador LangGraph (workflow principal)
│   ├── query_agent.py               # Coleta dados on-chain + mercado
│   ├── risk_agent.py                # Análise de riscos + LLM insights
│   ├── anomaly_agent.py             # Detecção de anomalias estatísticas
│   ├── report_agent.py              # Síntese em linguagem natural + LLM
│   └── visualization_agent.py       # Gera gráficos Plotly + PDF export
│
├── app/                             # Interface Streamlit
│   ├── __init__.py
│   ├── streamlit_app.py             # Dashboard interativo principal
│   └── config.py                    # Configurações da aplicação
│
├── tools/                           # Integrações com APIs externas
│   ├── __init__.py
│   ├── dune_tool.py                 # Dune Analytics API wrapper
│   ├── coingecko_tool.py            # CoinGecko API (preços e mercado)
│   ├── sql_tool.py                  # SQL queries em DuckDB local
│   └── wallet_tool.py               # Análise de carteiras
│
├── pipelines/                       # Pipelines de processamento
│   ├── __init__.py
│   ├── etl.py                       # ETL pipeline (Extract, Transform, Load)
│   └── cache.py                     # Sistema de cache com TTL
│
├── utils/                           # Utilitários e helpers
│   ├── __init__.py
│   ├── helpers.py                   # Funções auxiliares gerais
│   └── data_source_tracker.py       # Rastreamento de origem dos dados
│
├── tests/                           # Testes automatizados
│   ├── __init__.py
│   └── test_agents.py               # Testes dos agentes
│
├── reports/                         # Saída: relatórios PDF gerados
│   └── (vazio - preenchido em runtime)
│
├── temp_charts/                     # Saída: gráficos temporários
│   └── (vazio - preenchido em runtime)
│
├── llm_client.py                    # Cliente LLM wrapper (OpenAI)
├── main.py                          # Entry point (CLI)
├── requirements.txt                 # Dependências Python
├── .env.example                     # Template de variáveis de ambiente
└── README.md                        # Este arquivo
```

### 📊 Estrutura de Diretórios Criados em Runtime

Estes diretórios são criados automaticamente quando o sistema executa:

```
multi_agent_defi/
├── reports/
│   ├── DeFi_Report_uniswap_2026-05-25_14-30-15.pdf
│   ├── DeFi_Report_aave_2026-05-25_14-35-42.pdf
│   └── ... (outros PDFs gerados)
│
└── temp_charts/
    ├── uniswap_volume_chart.html
    ├── uniswap_price_chart.html
    └── ... (outros gráficos temporários)
```

---

## 📦 Instalação Completa

### Passo 1: Obter as Chaves de API

#### 1.1 Dune Analytics
1. Acesse https://dune.com
2. Crie uma conta gratuita
3. Vá para Settings → API Keys
4. Copie sua API Key (será usada como `DUNE_API_KEY`)

#### 1.2 OpenAI (obrigatório)
1. Acesse https://platform.openai.com
2. Crie uma conta
3. Vá para API Keys
4. Gere uma nova API Key (aparece apenas uma vez!)
5. Copie a chave (será usada como `OPENAI_API_KEY`)

#### 1.3 CoinGecko (opcional)
1. Acesse https://www.coingecko.com/api
2. Registre para a API free (não requer key) ou pro
3. Se optar por Pro, obtenha a API Key

### Passo 2: Download do Projeto

```bash
# Opção 1: Clonar via Git
git clone <seu_repositorio>
cd multi_agent_defi

# Opção 2: Download manual
# Extraia o arquivo ZIP na sua pasta desejada
cd multi_agent_defi
```

### Passo 3: Criar Ambiente Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Passo 4: Instalar Dependências

```bash
pip install -r requirements.txt
```

Isso instalará:
- langgraph (orquestração de agentes)
- langchain (framework LLM)
- streamlit (interface web)
- duckdb (banco local)
- plotly (gráficos)
- pandas/numpy (processamento)
- requests (HTTP client)
- python-dotenv (config)
- openai (LLM provider)
- e mais...

### Passo 5: Configurar Variáveis de Ambiente

```bash
# Copiar template
cp .env.example .env

# Editar .env com suas chaves
# Windows
notepad .env

# macOS/Linux
nano .env
```

Preencha seus valores:
```env
# OpenAI Configuration
OPENAI_API_KEY=sk-proj-sua-chave-aqui
USE_LLM=true

# Dune Analytics
DUNE_API_KEY=sua_chave_dune_aqui

# CoinGecko (opcional)
COINGECKO_API_KEY=sua_chave_coingecko_aqui

# LangChain Tracing (opcional, para observabilidade)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=sua_chave_langsmith_aqui
LANGCHAIN_PROJECT=defi-intelligence-system

# Ambiente
ENVIRONMENT=development
LLM_MODEL=gpt-4o
```

### Passo 6: Testar Instalação

```bash
# Teste simples do Python
python -c "import langgraph; print('✅ LangGraph instalado')"
python -c "import streamlit; print('✅ Streamlit instalado')"
python -c "import duckdb; print('✅ DuckDB instalado')"
python -c "from llm_client import LLMClient; print(LLMClient())"
```

---

## 🔐 Configuração OpenAI

### Por que OpenAI?

A integração com OpenAI (GPT-4o) permite:
- Recomendações inteligentes baseadas em análise profunda
- Insights gerados com modelos avançados
- Análise de padrões e anomalias com IA
- Resposta a perguntas complexas sobre DeFi
- Geração automática de relatórios detalhados

### Obter Chave da API OpenAI

1. **Acessar Platform OpenAI:**
   - Vá para https://platform.openai.com/api-keys
   - Clique em "Create new secret key"
   - **IMPORTANTE**: Copie a chave (aparece apenas uma vez!)

2. **Guardar Chave Seguramente:**
   - Nunca coloque no código
   - Armazene em arquivo `.env`
   - Nunca faça push de `.env` para Git

### Configuração no .env

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-proj-seu-api-key-aqui

# LLM Configuration
USE_LLM=true
LLM_MODEL=gpt-4o  # Modelos: gpt-4o, gpt-4-turbo, gpt-3.5-turbo
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=2000
```

### Validar Configuração

Teste a conexão OpenAI com um simples script:

```python
from llm_client import LLMClient

client = LLMClient()
print(f"LLM Status: {client}")
print(f"Disponível: {client.is_available()}")

if client.is_available():
    response = client.generate("Diga: Hello World")
    print(f"Resposta: {response}")
```

Resultado esperado:
```
LLM Status: LLMClient(openai, gpt-4o) - ✅ Disponível
Disponível: True
Resposta: Hello World
```

### Usar nos Agentes

**RiskAgent com OpenAI:**
```python
from agents.risk_agent import RiskAgent

risk_agent = RiskAgent(use_llm=True)
result = risk_agent.analyze_complete(unified_data, "aave")

# Acessar insights do OpenAI
if result.get("llm_insights"):
    analysis = result["llm_insights"]["analysis"]
    print(f"Análise: {analysis}")
    print(f"Model: {result['llm_insights']['model']}")  # gpt-4o
```

**ReportAgent com OpenAI:**
```python
from agents.report_agent import ReportAgent

report_agent = ReportAgent(use_llm=True)
report = report_agent.generate_comprehensive(
    question="Como está AAVE?",
    protocol="aave",
    unified_data=unified_data,
    risk_analysis=risk_analysis,
    anomalies=[]
)

print(report)
```

### Modelos Disponíveis

| Modelo | Input | Output | Velocidade | Uso Recomendado |
|--------|-------|--------|-----------|-----------------|
| gpt-4o | $5/1M | $15/1M | Rápido | **Padrão - melhor custo-benefício** |
| gpt-4-turbo | $10/1M | $30/1M | Médio | Tarefas complexas |
| gpt-3.5-turbo | $0.5/1M | $1.5/1M | Muito rápido | Testes, baixo custo |

### Custos Estimados

Para análise de 100 protocolos/dia:

**RiskAgent:**
- Tokens por análise: ~600
- Custo por análise: ~$0.015
- 100/dia: ~$1.50/dia = ~$45/mês

**ReportAgent:**
- Tokens por análise: ~800
- Custo por análise: ~$0.021
- 100/dia: ~$2.10/dia = ~$63/mês

**TOTAL**: ~$100-150/mês para 100 análises diárias

Monitorar gastos: https://platform.openai.com/account/billing/overview

### Troubleshooting OpenAI

**Erro: "OPENAI_API_KEY não configurada"**
```
Solução:
1. Verifique se .env existe
2. Verifique se a chave está correta: cat .env | grep OPENAI_API_KEY
3. Reinicie a aplicação
```

**Erro: "OpenAI API error: 401 Unauthorized"**
```
Solução:
1. Sua API key é inválida ou expirou
2. Vá para https://platform.openai.com/api-keys
3. Crie uma nova chave
4. Atualize seu .env
5. Teste novamente
```

**Erro: "RateLimitError"**
```
Solução:
1. Você atingiu o limite de rate de OpenAI
2. Espere alguns minutos
3. Considere upgrade de plano na OpenAI
4. Implemente cache em Fase 2
```

**Erro: "Timeout error (30s)"**
```
Solução:
1. Requisição demorou mais que 30 segundos
2. A rede pode estar lenta
3. OpenAI pode estar sobrecarregado
4. Aumentar timeout: LLMClient(timeout=60)
5. Tentar novamente em alguns minutos
```

---

## 📊 Fontes de Dados

### Integração com Múltiplas Fontes

O sistema coleta dados de múltiplas fontes confiáveis:

#### 1. **Dune Analytics** (Obrigatório para dados blockchain)

**O que fornece:**
- Volume de trading 24h
- Liquidez em pools
- Transações históricas
- Dados de usuários únicos
- Fees e comissões
- Whale movements

**Como configurar:**
1. Acesse [dune.com](https://dune.com)
2. Criar conta gratuita
3. Ir para "Settings" → "API"
4. Copiar API Key
5. Adicionar ao `.env`:
   ```env
   DUNE_API_KEY=sua-chave-dune-aqui
   ```

**Limite:**
- Versão Free: ~1 requisição/segundo
- Versão Premium: ~10 requisições/segundo

#### 2. **CoinGecko API** (Preços e mercado)

**O que fornece:**
- Preço atual da moeda
- Variação de preço (1h, 24h, 7d, 30d)
- Market cap
- Volume 24h
- Histórico de preços (7 dias)

**Vantagem:**
- API pública (sem chave necessária)
- Rápido e confiável
- Sem limite de taxa

**Como usar:**
```python
from tools.coingecko_tool import CoinGeckoTool
cg = CoinGeckoTool()
price = cg.get_price("ethereum")
```

#### 3. **SQL Tool** (Dados estruturados)

**Tipos de queries:**
- Análise de transações
- Dados de smart contracts
- Histórico de eventos
- Estatísticas de uso

**Exemplo:**
```python
from tools.sql_tool import SQLTool
sql = SQLTool()
result = sql.query("SELECT * FROM transactions WHERE protocol='uniswap'")
```

### Identificar Origem dos Dados (Real vs Simulado)

A aplicação **rastreia automaticamente** todas as fontes de dados:

- **🟢 Dados Reais**: Vindo das APIs (Dune Analytics + CoinGecko)
- **🔴 Dados Simulados**: Fallback usado quando as APIs falham

**Onde ver a informação:**

1. **No Streamlit (Interface Visual)**
   ```
   ✅ Análise concluída com sucesso!
   
   🟢 Dados Reais: 6/9          (ou 🔴 Dados Simulados: 3/9)
   📊 Taxa Real: 66.7%
   ⚠️ API com falhas - usando fallback
   ```

2. **No Terminal/Console**
   ```
   [DataSource] 🟢 REAL | Dune Volume - UNISWAP | Dados da API Dune
   [DataSource] 🟢 REAL | CoinGecko Price - ETHEREUM | Dados da API CoinGecko
   [DataSource] 🔴 SIMULATED | Dune Liquidity - AAVE | API falhou, usando simulado
   ```

3. **Clique em "📋 Detalhes das Fontes de Dados"** para ver lista completa

### Indicadores de Status

**✅ Sistema Funcionando Perfeitamente (100% Real)**
```
Total de fontes: 9
🟢 Dados Reais: 9
🔴 Dados Simulados: 0
Percentual de dados reais: 100%
Status: ✅ Usando APIs reais
```

**⚠️ Parcial (Alguns Fallbacks)**
```
Total de fontes: 9
🟢 Dados Reais: 6
🔴 Dados Simulados: 3
Percentual de dados reais: 66.7%
Status: ⚠️ Usando dados simulados como fallback
```

O que pode ter acontecido:
- Dune Analytics API está fora/lenta
- Conexão de internet instável
- Rate limit da API atingido
- Verificar variáveis de ambiente (DUNE_API_KEY, COINGECKO_API_KEY)

### Como Forçar Dados Reais

1. **Configurar API Keys**
   ```bash
   # Editar .env
   DUNE_API_KEY=seu_api_key_aqui
   COINGECKO_API_KEY=seu_api_key_aqui
   ```

2. **Reiniciar Streamlit**
   ```bash
   # Feche o Streamlit (Ctrl+C)
   # Inicie novamente
   streamlit run app/streamlit_app.py
   ```

3. **Verificar Logs**
   Os logs no terminal mostram exatamente o que aconteceu em cada chamada de API

---

## 🔧 Guia de Uso

### Via Interface Streamlit

#### Passo 1: Iniciar
```bash
streamlit run app/streamlit_app.py
```

#### Passo 2: Selecionar Protocolo
- Dropdown com protocolos disponíveis
- Exemplo: Uniswap, Aave, Curve, Lido, OpenSea, etc

#### Passo 3: Fazer Pergunta
- Digite uma pergunta sobre o protocolo
- Exemplos:
  - "Qual é o risco atual?"
  - "Como foi o volume nos últimos 7 dias?"
  - "Quais são as principais oportunidades?"

#### Passo 4: Analisar
- Clique em "Analisar"
- Aguarde (primeiro uso leva 15-30 segundos)
- Veja resultados em abas diferentes

#### Passo 5: Visualizar Resultados

**5 Abas de Resultados:**
- 📊 **Dashboard**: Métricas principais
- 📋 **Relatório Completo**: Análise detalhada com insights IA
- ⚠️ **Análise de Riscos**: Score de risco e alertas
- 🔎 **Anomalias**: Padrões suspeitos detectados
- 📈 **Gráficos**: Visualizações dos dados

#### Passo 6: Baixar Relatório
- Clique em "Baixar Relatório (PDF)"
- Arquivo salvo em `reports/DeFi_Report_[protocolo]_[timestamp].pdf`

### Via Linha de Comando

```python
from agents.orchestrator import run_defi_analysis

result = run_defi_analysis(
    question="Quais são os riscos do Aave?",
    protocol="aave"
)

print(result["report"])
print(f"Risk Score: {result['risk_analysis']['risk_score']}")
print(f"Anomalies: {result['anomalies']}")
print(f"PDF: {result['pdf_file']}")
```

### Exemplos de Perguntas

**Análise de Risco:**
- "Qual é o nível de risco atual do protocolo?"
- "Quais são os principais riscos para USDC em Aave?"
- "Como está a distribuição de liquidez?"

**Performance:**
- "Qual foi o volume de trading nos últimos 7 dias?"
- "Como foi a performance comparada com semana anterior?"
- "Quais são os pares mais tradados?"

**Oportunidades:**
- "Quais são as melhores oportunidades de yield?"
- "Onde está a liquidez concentrada?"
- "Há oportunidades de arbitragem?"

**Dados Específicos:**
- "Qual é o preço atual do token?"
- "Qual é a TVL total?"
- "Quantos usuários únicos tem?"

---

## 🧠 Arquitetura do Projeto

### Arquitetura do Fluxo de Grafos (LangGraph)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     ENTRADA DO USUÁRIO                                  │
│                  Pergunta + Protocolo                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 🔍 QUERY AGENT - Coleta Dados Unificados                               │
│  ├─ Busca volume on-chain (Dune)                                        │
│  ├─ Busca preços (CoinGecko)                                            │
│  └─ Retorna dados unificados em formato estruturado                     │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ ⚠️ RISK AGENT - Análise de 5 Tipos de Risco                            │
│  ├─ Whale Risk (movimentos > $1M)                                       │
│  ├─ Volume Risk (análise de volume)                                     │
│  ├─ Liquidity Risk (saúde de liquidez)                                  │
│  ├─ Price Risk (mudanças de preço)                                      │
│  ├─ Smart Contract Risk (histórico auditorias)                          │
│  ├─ LLM Insights (com OpenAI para contexto)                             │
│  └─ Retorna score de risco (0-10) + recomendações                       │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 🔎 ANOMALY AGENT - Detecção de 8 Anomalias                             │
│  ├─ Volume Spike (Z-score > 2.5)                                        │
│  ├─ Price Spike (Z-score > 2.0)                                         │
│  ├─ Correlation Breakdown (Corr < 0.3)                                  │
│  ├─ Liquidity Drain (Queda > 30%)                                       │
│  ├─ Whale Movement (Transfer > $1M)                                     │
│  ├─ Volatility Spike (Vol > 2x média)                                   │
│  ├─ Fee Anomaly (Z-score > 2.0)                                         │
│  ├─ Dominance Change (Ranking alterado)                                 │
│  └─ Retorna lista de anomalias com severidade                           │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 📋 REPORT AGENT - Síntese em Linguagem Natural                         │
│  ├─ Executive Summary                                                   │
│  ├─ On-Chain Analysis (com dados do Dune)                               │
│  ├─ Market Analysis (com dados do CoinGecko)                            │
│  ├─ Risk Assessment (com insights do RiskAgent)                         │
│  ├─ Anomalies Section (com insights IA do OpenAI)                       │
│  ├─ Insights (gerados com LLM para contexto)                            │
│  ├─ Recommendations (personalizadas com OpenAI)                         │
│  ├─ Conclusion (síntese final)                                          │
│  ├─ Useful Links (referências)                                          │
│  └─ Retorna relatório formatado com markdown                            │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 📊 VISUALIZATION AGENT - Gera 6 Gráficos Plotly                        │
│  ├─ Volume Chart (bar chart com volume 24h)                             │
│  ├─ Price Chart (line chart com histórico 7d)                           │
│  ├─ Correlation Chart (gauge com correlação)                            │
│  ├─ Liquidity Chart (health indicator)                                  │
│  ├─ Risk Gauge (score 0-10 com ranges)                                  │
│  ├─ Anomalies Chart (bar com severidades)                               │
│  └─ Retorna charts HTML e objetos Plotly                                │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 📄 PDF EXPORT - Gera PDF com Relatório + Gráficos                      │
│  ├─ Converter Plotly → PNG (alta resolução)                             │
│  ├─ Compilar: Relatório + Imagens                                       │
│  └─ Retorna caminho do arquivo PDF                                      │
└─────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                     SAÍDA FINAL                                         │
│  ├─ Relatório completo (texto)                                          │
│  ├─ Análise de riscos (estruturado)                                     │
│  ├─ Anomalias detectadas (lista)                                        │
│  ├─ Gráficos interativos (Plotly)                                       │
│  ├─ PDF exportável                                                      │
│  └─ Streamlit UI com 5 abas de resultados                               │
└─────────────────────────────────────────────────────────────────────────┘
```

### Fluxo de Execução Sequencial

```
1. Query Agent (2.3s)
   ├─ Busca volume on-chain (Dune)
   ├─ Busca preços (CoinGecko)
   └─ Retorna dados unificados

2. Risk Agent (1.8s)
   ├─ Analisa whale movements
   ├─ Avalia volume risk
   ├─ Verifica liquidez
   ├─ Gera insights com LLM (OpenAI)
   └─ Retorna score de risco

3. Anomaly Agent (0.5s)
   ├─ Detecta volume spikes
   ├─ Identifica price anomalies
   ├─ Analisa correlações
   └─ Retorna anomalias detectadas

4. Report Agent (3.2s)
   ├─ Sintetiza dados
   ├─ Gera insights com LLM
   ├─ Cria recomendações com OpenAI
   └─ Retorna relatório formatado

5. Visualization Agent (1.1s)
   ├─ Cria gráficos Plotly
   ├─ Gera charts interativos
   └─ Retorna visualizações

6. PDF Export (1.5s)
   ├─ Compila resultado final
   └─ Exporta para PDF

TOTAL: ~10-15 segundos por análise completa
```

## 📈 Exemplos de Análise

### Exemplo 1: Análise de Volume
```
Pergunta: "Qual protocolo teve maior crescimento em volume?"

Resposta:
- Uniswap: $2.5B volume 24h (+45% vs média)
- Aave: $800M volume 24h (+15% vs média)
- Curve: $600M volume 24h (-5% vs média)

Anomalias detectadas: Volume spike em Uniswap
Risco: Medium (Score 5.2/10)
```

### Exemplo 2: Análise de Riscos
```
Pergunta: "Quais são os riscos em Aave?"

Resposta:
- Whale Risk: Low
- Volume Risk: Medium (Volume baixo detectado)
- Liquidity Risk: Low (Saúde: Excellent)
- Price Risk: Medium (Mudança +8%)

Score de Risco: 4.5/10 (MEDIUM)
Recomendação: Monitorar próximas 24h
```

## 🔍 Detecção de Anomalias

O sistema detecta 8 tipos de anomalias:

1. **Volume Spike**: Aumento anormal de volume on-chain
2. **Price Spike**: Mudança abrupta de preço
3. **Correlation Breakdown**: Preço e volume desacoplados
4. **Liquidity Drain**: Liquidez caindo anormalmente
5. **Whale Movement**: Transferências grandes detectadas
6. **Volatility Spike**: Volatilidade acima do normal
7. **Fee Anomaly**: Geração de fees anormalmente alta
8. **Dominance Change**: Mudança de ranking no market cap

---

## 👨‍💻 Desenvolvimento

### Adicionar Novo Agente

```python
# agents/my_agent.py

class MyAgent:
    """Meu novo agente"""
    
    def __init__(self):
        pass
    
    def analyze(self, unified_data: Dict[str, Any]) -> Dict[str, Any]:
        """Análise principal"""
        return {}

# agents/orchestrator.py

from my_agent import MyAgent

class DEFIOrchestratorSystem:
    def __init__(self, ...):
        # ...
        self.my_agent = MyAgent()
    
    def _build_workflow(self):
        workflow = StateGraph(GraphState)
        
        # Adicionar node
        workflow.add_node("my_agent", self._my_agent_node)
        
        # Adicionar edge
        workflow.add_edge("previous_agent", "my_agent")
        workflow.add_edge("my_agent", "next_agent")
    
    def _my_agent_node(self, state: GraphState) -> GraphState:
        """Node para meu agente"""
        print("[MyAgent] Iniciando...")
        
        result = self.my_agent.analyze(state["unified_data"])
        state["my_result"] = result
        
        print("[MyAgent] ✅ Concluído")
        return state
```

### Adicionar Nova Tool (API)

```python
# tools/my_api_tool.py

class MyAPITool:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.example.com"
    
    def get_data(self, param: str) -> Dict:
        """Obter dados da API"""
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        try:
            response = requests.get(
                f"{self.base_url}/endpoint",
                headers=headers,
                params={"param": param}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
```

### Adicionar Nova Métrica

**Passo 1: Query Agent**
```python
def _get_my_metric(self, protocol: str) -> Dict:
    """Obter minha métrica"""
    data = self.dune.run_query(
        query_id=NEW_QUERY_ID,
        params={"protocol": protocol}
    )
    return data.get('data', [{}])[0]

def analyze_protocol_complete(self, protocol: str):
    # ...
    my_metric = self._get_my_metric(protocol)
    combined_analysis["my_metrics"] = {
        "value": my_metric.get("value", 0)
    }
```

**Passo 2: Risk Agent**
```python
def _assess_my_risk(self, unified_data):
    """Avaliar risco da minha métrica"""
    my_value = unified_data.get("my_metrics", {}).get("value", 0)
    
    if my_value > threshold:
        return {"status": "high", "risk_level": 8}
    return {"status": "low", "risk_level": 2}
```

**Passo 3: Report Agent**
```python
def _generate_my_section(self, unified_data):
    """Gerar seção do relatório"""
    my_metrics = unified_data.get("my_metrics", {})
    
    return f"""
📊 MEU MÉTRICA
═══════════════════════════════════════════════════════════════════════════

Valor: {my_metrics.get("value", 0)}
"""
```

### Testes

```python
# tests/test_my_agent.py

import pytest
from agents.my_agent import MyAgent

class TestMyAgent:
    @pytest.fixture
    def agent(self):
        return MyAgent()
    
    def test_initialization(self, agent):
        assert agent is not None
    
    def test_analyze(self, agent):
        unified_data = {
            "dune_metrics": {},
            "coingecko_metrics": {}
        }
        result = agent.analyze(unified_data)
        assert isinstance(result, dict)

# Executar testes
# pytest tests/ -v
# pytest tests/test_my_agent.py::TestMyAgent::test_analyze -v
```

### Performance

**Tempos de execução estimados:**
- Query Agent: ~2.3s (APIs Dune + CoinGecko)
- Risk Agent: ~1.8s (Análise + LLM)
- Anomaly Agent: ~0.5s (Processamento)
- Report Agent: ~3.2s (Síntese + LLM)
- Visualization Agent: ~1.1s (Gráficos)
- **Total**: ~9-15s por análise completa

### Segurança

- Chaves de API armazenadas em `.env` (nunca commit no Git)
- DuckDB local (sem dados na nuvem)
- Cache com TTL (tempo de vida)
- Validação de entrada

---

## 🐛 Troubleshooting

### Erro: "ModuleNotFoundError: No module named 'X'"

**Causa**: Dependência não instalada

**Solução:**
```bash
pip install -r requirements.txt
# ou instale manualmente
pip install openai duckdb streamlit langgraph
```

### Erro: "OPENAI_API_KEY não encontrada"

**Causa**: Arquivo .env não configurado

**Solução:**
```bash
# 1. Criar arquivo .env
cp .env.example .env

# 2. Editar .env e adicionar sua chave
# OPENAI_API_KEY=sk-proj-seu-api-key-aqui

# 3. Verificar se existe
cat .env | grep OPENAI_API_KEY
```

### Erro: "ConnectionError: Failed to connect to Dune API"

**Causa**: Chave Dune inválida ou sem internet

**Solução:**
```bash
# 1. Verificar chave
cat .env | grep DUNE_API_KEY

# 2. Testar conexão
ping dune.com

# 3. Se offline, sistema usa cache e dados simulados
```

### Erro: "Streamlit port 8501 already in use"

**Causa**: Streamlit já rodando em outra aba

**Solução:**
```bash
# 1. Matar processo anterior
pkill -f streamlit  # Linux/macOS
taskkill /IM streamlit /F  # Windows

# 2. Ou usar porta diferente
streamlit run app/streamlit_app.py --server.port 8502
```

### Erro: "PDF generation failed: kaleido not found"

**Causa**: Biblioteca para converter gráficos faltando

**Solução:**
```bash
pip install kaleido
# Se erro persistir, tente:
pip install --upgrade kaleido
```

### Erro: "Out of memory error"

**Causa**: Muitos dados sendo processados

**Solução:**
```bash
# 1. Aumentar RAM alocada
export PYTHONUNBUFFERED=1

# 2. Processar em chunks
# 3. Aumentar swap do sistema
```

### Erro: "DUCKDB.Error: Syntax error in SQL"

**Causa**: Query SQL inválida

**Solução:**
```python
# Teste a query manualmente
import duckdb
conn = duckdb.connect()
conn.execute("SELECT * FROM data LIMIT 5")
```

### Erro: "Rate limit exceeded from API"

**Causa**: Muitas requisições em pouco tempo

**Solução:**
```python
import time
time.sleep(2)  # Aguardar 2 segundos entre requisições
```

### Erro: "OpenAI API error: 401 Unauthorized"

**Causa**: Chave OpenAI inválida ou expirada

**Solução:**
```bash
# 1. Vá para https://platform.openai.com/api-keys
# 2. Crie uma nova chave
# 3. Atualize seu .env
# 4. Teste novamente
```

### Logs para Debugging

**Ativar logs detalhados:**

```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

**Ver logs em tempo real:**

```bash
tail -f logs/app.log  # Linux/macOS
type nul >> logs/app.log  # Windows (criar arquivo)
```

### Performance

**Se o sistema está lento:**

1. **Verificar CPU:**
   ```bash
   htop  # Linux/macOS
   taskmgr  # Windows (Task Manager)
   ```

2. **Limpar cache:**
   ```bash
   rm -rf __pycache__
   rm -rf .pytest_cache
   rm -rf .streamlit/cache
   ```

3. **Otimizar queries:**
   - Adicionar índices
   - Limitar resultado com LIMIT
   - Usar cache

4. **Aumentar recursos:**
   - RAM disponível
   - Conexão de internet (para APIs)
   - Armazenamento

---

## 📚 Recursos Adicionais

### Documentação Oficial

- [Dune Analytics API](https://dune.com/docs)
- [CoinGecko API](https://www.coingecko.com/api/documentation)
- [OpenAI API](https://platform.openai.com/docs)
- [LangChain Docs](https://python.langchain.com/)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/)

### Ferramentas Recomendadas

- **LangSmith**: https://smith.langchain.com (observabilidade)
- **Dune Studio**: https://dune.com (queries SQL)
- **VS Code**: Editor de código recomendado
- **Thunder Client**: Testar APIs

---

## 📝 Convenções de Código

### Type Hints

```python
from typing import Dict, List, Any

def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analisa dados.
    
    Args:
        data: Dicionário com dados
    
    Returns:
        Resultado da análise
    """
    pass
```

### Logging

```python
import logging

logger = logging.getLogger(__name__)

logger.info(f"[AgentName] Iniciando...")
logger.error(f"[AgentName] Erro: {str(e)}")
print("[AgentName] ✅ Concluído")  # Para Streamlit
```

### Customizar Visualizações

```python
# agents/visualization_agent.py

import plotly.graph_objects as go

def _create_my_chart(self, protocol, unified_data):
    """Cria meu gráfico"""
    
    data = unified_data.get("my_metrics", {})
    
    fig = go.Figure(data=[
        go.Bar(
            x=["Métrica"],
            y=[data.get("value", 0)],
            marker=dict(color='rgba(99, 110, 250, 0.8)')
        )
    ])
    
    fig.update_layout(
        title=f"Minha Métrica - {protocol.upper()}",
        height=400,
        template="plotly_white"
    )
    
    return {
        "name": "my_chart",
        "title": "Minha Métrica",
        "figure": fig.to_html(div_id="my-chart")
    }
```

---

## ✅ Checklist de Configuração

- ☐ Obter API key do OpenAI
- ☐ Obter API key do Dune Analytics
- ☐ Instalar: `pip install -r requirements.txt`
- ☐ Criar arquivo `.env`
- ☐ Adicionar OPENAI_API_KEY=sk-proj-...
- ☐ Adicionar DUNE_API_KEY=...
- ☐ Testar: `python -c "from llm_client import LLMClient; print(LLMClient())"`
- ☐ Verificar: Deve mostrar "✅ Cliente OpenAI inicializado"
- ☐ Executar: `python test_api_integration.py`
- ☐ Validar: Todos os testes passando
- ☐ Iniciar: `streamlit run app/streamlit_app.py`

---

## 📝 Licença

MIT License - Veja LICENSE.md para detalhes

---

## 🤝 Contribuições

Contribuições são bem-vindas! Por favor:

1. Fork o repositório
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

### Diretrizes

- Mantenha compatibilidade com Python 3.11+
- Adicione testes para novas funcionalidades
- Atualize documentação se necessário
- Siga PEP 8 style guide
- Inclua type hints em funções

---

## 📧 Suporte

Para dúvidas ou issues:
- Abra uma issue no GitHub
- Consulte a documentação
- Verifique o FAQ
- Abra uma discussão no GitHub Discussions

---

## 🙏 Agradecimentos

- OpenAI pela excelente API GPT-4o
- Dune Analytics pelos dados blockchain
- LangChain/LangGraph pela orquestração
- Comunidade DeFi pela inspiração

---

**Última atualização:** 25 de Maio de 2026

**Versão:** 1.0.0 | **Status:** Production Ready ✅

**Desenvolvido com ❤️ para a comunidade DeFi**
