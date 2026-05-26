import streamlit as st
from typing import Dict, List, Any
import pandas as pd

class UIHelpers:
    """Funções auxiliares para UI do Streamlit"""
    
    @staticmethod
    def format_currency(value: float, decimals: int = 2) -> str:
        """Formata valor em moeda"""
        if value >= 1e9:
            return f"${value/1e9:.{decimals}f}B"
        elif value >= 1e6:
            return f"${value/1e6:.{decimals}f}M"
        elif value >= 1e3:
            return f"${value/1e3:.{decimals}f}K"
        else:
            return f"${value:.{decimals}f}"
    
    @staticmethod
    def format_percentage(value: float, decimals: int = 2) -> str:
        """Formata percentual"""
        return f"{value:+.{decimals}f}%"
    
    @staticmethod
    def get_color_for_sentiment(value: float) -> str:
        """Retorna cor baseada no sentimento"""
        if value > 10:
            return "🟢"
        elif value > 0:
            return "🟡"
        else:
            return "🔴"
    
    @staticmethod
    def get_risk_color(risk_level: str) -> str:
        """Retorna cor para nível de risco"""
        risk_colors = {
            "Low": "🟢",
            "Medium": "🟡",
            "High": "🔴",
            "Unknown": "⚪"
        }
        return risk_colors.get(risk_level, "⚪")
    
    @staticmethod
    def display_metric(label: str, value: Any, delta: str = None, color: str = None):
        """Exibe métrica com estilo"""
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"**{label}**")
            with col2:
                if color:
                    st.write(color)
            st.write(f"### {value}")
            if delta:
                st.write(f"_{delta}_")

class DataHelpers:
    """Funções auxiliares para manipulação de dados"""
    
    @staticmethod
    def create_summary_table(unified_data: Dict[str, Any]) -> pd.DataFrame:
        """Cria tabela resumida de dados"""
        dune = unified_data.get("dune_metrics", {})
        coingecko = unified_data.get("coingecko_metrics", {})
        
        summary_data = {
            "Métrica": [
                "Volume 24h",
                "Liquidez",
                "Fees 24h",
                "Preço",
                "Market Cap",
                "Preço Mudança 24h"
            ],
            "Valor": [
                UIHelpers.format_currency(dune.get("volume_24h_usd", 0)),
                UIHelpers.format_currency(dune.get("liquidity_usd", 0)),
                UIHelpers.format_currency(dune.get("fees_24h_usd", 0)),
                f"${coingecko.get('market_cap_usd', 0)/1e9:.2f}B",
                UIHelpers.format_currency(coingecko.get("market_cap_usd", 0)),
                UIHelpers.format_percentage(coingecko.get("price_change_24h_percent", 0))
            ]
        }
        
        return pd.DataFrame(summary_data)
    
    @staticmethod
    def create_anomalies_table(anomalies: List[Dict]) -> pd.DataFrame:
        """Cria tabela de anomalias"""
        if not anomalies:
            return pd.DataFrame()
        
        data = []
        for anomaly in anomalies:
            data.append({
                "Tipo": anomaly.get("anomaly_type", ""),
                "Severidade": f"{anomaly.get('severity', 0)}/10",
                "Descrição": anomaly.get("description", ""),
                "Timestamp": anomaly.get("timestamp", "")
            })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def create_risk_breakdown(risk_analysis: Dict[str, Any]) -> Dict[str, int]:
        """Cria breakdown de riscos"""
        return {
            "Whale Risk": risk_analysis.get("whale_risk", {}).get("risk_level", 0),
            "Volume Risk": risk_analysis.get("volume_risk", {}).get("risk_level", 0),
            "Liquidity Risk": risk_analysis.get("liquidity_risk", {}).get("risk_level", 0),
            "Price Risk": risk_analysis.get("price_risk", {}).get("risk_level", 0)
        }

class ValidationHelpers:
    """Funções para validação de entrada"""
    
    @staticmethod
    def validate_api_key(api_key: str) -> bool:
        """Valida se API key não está vazia"""
        return bool(api_key and len(api_key) > 10)
    
    @staticmethod
    def validate_protocol(protocol: str, supported: List[str]) -> bool:
        """Valida se protocolo é suportado"""
        return protocol.lower() in [p.lower() for p in supported]
    
    @staticmethod
    def validate_question(question: str) -> bool:
        """Valida se pergunta é válida"""
        return bool(question and len(question) > 5)
