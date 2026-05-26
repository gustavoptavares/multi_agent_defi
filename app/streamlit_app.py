import streamlit as st
import os
from dotenv import load_dotenv
import sys

load_dotenv()

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import get_config
from agents.orchestrator import DEFIOrchestratorSystem
from utils.helpers import UIHelpers, DataHelpers, ValidationHelpers
from utils.data_source_tracker import get_tracker

st.set_page_config(
    page_title="DeFi Intelligence System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main {
        padding: 0px 0px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

config = get_config()

with st.sidebar:
    st.image("https://via.placeholder.com/200", width=200)
    st.title("⚙️ Configurações")
    
    protocol = st.selectbox(
        "Selecione o Protocolo DeFi",
        config.SUPPORTED_PROTOCOLS,
        index=0
    )
    
    st.divider()
    
    st.subheader("📋 Sobre")
    st.write("""
    Sistema de Inteligência DeFi Multi-Agente que:
    
    - 🔍 Analisa dados on-chain (Dune Analytics)
    - 💰 Monitora preços e mercado (CoinGecko)
    - ⚠️ Detecta riscos automaticamente
    - 🔎 Identifica anomalias
    - 📊 Gera gráficos interativos
    - 📄 Cria relatórios completos
    """)

st.title("📊 Multi-Agent DeFi Intelligence System")

st.write("""
Bem-vindo ao sistema de análise de inteligência DeFi! 

Este sistema utiliza múltiplos agentes de IA para analisar dados on-chain e de mercado,
detectar riscos, identificar anomalias e gerar insights automáticos.
""")

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("🎯 Protocolos Suportados", len(config.SUPPORTED_PROTOCOLS))

with col2:
    st.metric("🤖 Agentes Ativos", 6)

with col3:
    st.metric("📈 Última Atualização", "Agora")

st.divider()

st.subheader("❓ Faça uma pergunta sobre DeFi")

question_input = st.text_area(
    "Digite sua pergunta em linguagem natural:",
    placeholder="Ex: Qual protocolo teve maior crescimento nas últimas 24h?",
    height=100
)

col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])

with col_btn1:
    analyze_button = st.button("🚀 Analisar", use_container_width=True, type="primary")

with col_btn2:
    clear_button = st.button("🧹 Limpar", use_container_width=True)

with col_btn3:
    tutorial_button = st.button("📖 Tutorial", use_container_width=True)

if clear_button:
    st.cache_data.clear()
    st.success("Cache limpo!")

if tutorial_button:
    with st.expander("📖 Como usar o sistema"):
        st.write("""
        1. **Selecione o Protocolo**: Choose from the sidebar which DeFi protocol you want to analyze
        2. **Faça sua pergunta**: Digite uma pergunta sobre o protocolo em linguagem natural
        3. **Aperte Analisar**: O sistema executará todos os agentes em cascata
        4. **Visualize os resultados**: Veja dados, riscos, anomalias e recomendações
        
        **Exemplos de perguntas:**
        - Qual é o risco atual do protocolo X?
        - Como está o volume de trading?
        - Existem anomalias detectadas?
        - Qual é o preço atual do token?
        """)

if analyze_button:
    if not ValidationHelpers.validate_question(question_input):
        st.error("❌ Por favor, digite uma pergunta válida (mínimo 5 caracteres)")
    elif not config.DUNE_API_KEY:
        st.error("❌ DUNE_API_KEY não configurada no .env")
    else:
        with st.spinner("🔄 Analisando com múltiplos agentes... Isso pode levar alguns segundos"):
            try:
                orchestrator = DEFIOrchestratorSystem(
                    dune_api_key=config.DUNE_API_KEY,
                    coingecko_api_key=config.COINGECKO_API_KEY
                )
                
                result = orchestrator.run_full_analysis(
                    question=question_input,
                    protocol=protocol
                )
                
                st.success("✅ Análise concluída com sucesso!")
                
                tracker = get_tracker()
                summary = tracker.get_summary()
                
                col_tracker1, col_tracker2, col_tracker3 = st.columns(3)
                with col_tracker1:
                    if summary['using_real_apis']:
                        st.success(f"🟢 Dados Reais: {summary['real_data']}/{summary['total_sources']}")
                    else:
                        st.warning(f"🔴 Dados Simulados: {summary['simulated_data']}/{summary['total_sources']}")
                
                with col_tracker2:
                    st.info(f"📊 Taxa Real: {summary['real_percentage']}%")
                
                with col_tracker3:
                    if not summary['using_real_apis']:
                        st.warning("⚠️ API com falhas - usando fallback")
                
                with st.expander("📋 Detalhes das Fontes de Dados"):
                    for entry in tracker.log_entries:
                        st.text(entry)
                
                st.divider()
                
                tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "📋 Relatório", "⚠️ Riscos", "🔎 Anomalias", "📈 Gráficos"])
                
                with tab1:
                    st.subheader(f"Dashboard - {protocol.upper()}")
                    
                    unified_data = result.get("unified_data", {})
                    dune = unified_data.get("dune_metrics", {})
                    coingecko = unified_data.get("coingecko_metrics", {})
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric(
                            "Volume 24h",
                            UIHelpers.format_currency(dune.get("volume_24h_usd", 0))
                        )
                    
                    with col2:
                        st.metric(
                            "Liquidez",
                            UIHelpers.format_currency(dune.get("liquidity_usd", 0))
                        )
                    
                    with col3:
                        st.metric(
                            "Fees 24h",
                            UIHelpers.format_currency(dune.get("fees_24h_usd", 0))
                        )
                    
                    with col4:
                        st.metric(
                            "Preço Mudança",
                            UIHelpers.format_percentage(coingecko.get("price_change_24h_percent", 0))
                        )
                    
                    st.divider()
                    
                    st.subheader("📊 Tabela Resumida")
                    summary_table = DataHelpers.create_summary_table(unified_data)
                    st.dataframe(summary_table, use_container_width=True)
                
                with tab2:
                    st.subheader("📋 Relatório Completo")
                    report = result.get("report", "Nenhum relatório disponível")
                    st.text(report)
                    
                    st.divider()
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.download_button(
                            label="📄 Baixar Relatório (PDF)",
                            data=open(result.get("pdf_file", ""), "rb").read() if result.get("pdf_file") and os.path.exists(result.get("pdf_file", "")) else b"",
                            file_name=f"defi_report_{protocol}.pdf",
                            mime="application/pdf",
                            disabled=not (result.get("pdf_file") and os.path.exists(result.get("pdf_file", "")))
                        )
                    
                    with col2:
                        st.download_button(
                            label="📥 Baixar Relatório (TXT)",
                            data=report,
                            file_name=f"defi_report_{protocol}.txt",
                            mime="text/plain"
                        )
                
                with tab3:
                    st.subheader("⚠️ Análise de Riscos")
                    risk_analysis = result.get("risk_analysis", {})
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric(
                            "Score de Risco",
                            f"{risk_analysis.get('risk_score', 0):.1f}/10"
                        )
                    
                    with col2:
                        risk_level = risk_analysis.get("overall_risk_level", "Unknown")
                        st.metric(
                            "Nível de Risco",
                            f"{UIHelpers.get_risk_color(risk_level)} {risk_level}"
                        )
                    
                    st.divider()
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Whale Risk:**", risk_analysis.get("whale_risk", {}).get("status", "N/A").upper())
                        st.write("**Volume Risk:**", risk_analysis.get("volume_risk", {}).get("status", "N/A").upper())
                    
                    with col2:
                        st.write("**Liquidity Risk:**", risk_analysis.get("liquidity_risk", {}).get("status", "N/A").upper())
                        st.write("**Price Risk:**", risk_analysis.get("price_risk", {}).get("status", "N/A").upper())
                    
                    st.divider()
                    
                    alerts = risk_analysis.get("alerts", [])
                    if alerts:
                        st.subheader("🚨 Alertas")
                        for alert in alerts:
                            st.warning(f"[{alert.get('severity').upper()}] {alert.get('message')}")
                    
                    recommendations = risk_analysis.get("recommendations", [])
                    if recommendations:
                        st.subheader("💡 Recomendações")
                        for i, rec in enumerate(recommendations, 1):
                            st.info(f"{i}. {rec}")
                
                with tab4:
                    st.subheader("🔎 Anomalias Detectadas")
                    anomalies = result.get("anomalies", [])
                    
                    if anomalies:
                        anomaly_table = DataHelpers.create_anomalies_table(anomalies)
                        st.dataframe(anomaly_table, use_container_width=True)
                    else:
                        st.info("✅ Nenhuma anomalia significativa detectada")
                
                with tab5:
                    st.subheader("📈 Gráficos Interativos")
                    charts = result.get("charts", [])
                    
                    if charts:
                        for chart in charts:
                            st.subheader(chart.get("title", "Chart"))
                            st.components.v1.html(chart.get("figure", ""), height=400)
                    else:
                        st.info("Nenhum gráfico disponível")
            
            except Exception as e:
                st.error(f"❌ Erro ao executar análise: {str(e)}")
                st.write("Por favor, verifique suas chaves de API e tente novamente.")

st.divider()

st.markdown("""
---
**Multi-Agent DeFi Intelligence System** | Powered by LangGraph & LangChain
""")
