from typing import Dict, List, Any
import pandas as pd
from datetime import datetime
from llm_client import LLMClient

class ReportAgent:
    """
    Report Agent - Gera resumo executivo, insights sofisticados via LLM e recomendações
    """
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm = None
        
        if use_llm:
            self.llm = LLMClient()
            if not self.llm.is_available():
                print("[Report Agent] [WARN] LLM nao disponivel, usando templates heuristicos")
                self.use_llm = False
    
    def generate_comprehensive(
        self,
        question: str,
        protocol: str,
        unified_data: Dict[str, Any],
        risk_analysis: Dict[str, Any],
        anomalies: List[Dict]
    ) -> str:
        """
        Gera relatório completo com heurísticas + insights LLM
        """
        print(f"[Report Agent] Gerando relatório para {protocol}")
        
        try:
            report_sections = []
            
            report_sections.append(self._generate_header(question, protocol, unified_data))
            report_sections.append(self._generate_executive_summary(protocol, unified_data, risk_analysis))
            report_sections.append(self._generate_on_chain_analysis(unified_data))
            report_sections.append(self._generate_market_analysis(unified_data))
            report_sections.append(self._generate_risk_assessment(risk_analysis))
            report_sections.append(self._generate_anomalies_section(anomalies))
            
            llm_insights_section = self._generate_llm_insights(protocol, unified_data, risk_analysis, anomalies)
            if llm_insights_section:
                report_sections.append(llm_insights_section)
            else:
                report_sections.append(self._generate_insights(protocol, unified_data, risk_analysis))
            
            report_sections.append(self._generate_recommendations(unified_data, risk_analysis))
            report_sections.append(self._generate_conclusion(protocol, unified_data))
            
            report = "\n\n".join(report_sections)
            print(f"[Report Agent] [OK] Relatorio gerado com sucesso")
            return report
        
        except Exception as e:
            print(f"[Report Agent] [ERROR] Erro: {str(e)}")
            return f"Erro ao gerar relatório: {str(e)}"
    
    def _generate_header(self, question: str, protocol: str, unified_data: Dict) -> str:
        """Gera cabeçalho do relatório"""
        timestamp = unified_data.get("timestamp", "N/A")
        
        return f"""
═══════════════════════════════════════════════════════════════════════════
📊 RELATÓRIO DE INTELIGÊNCIA DEFI - {protocol.upper()}
═══════════════════════════════════════════════════════════════════════════

Pergunta: {question}
Protocolo: {protocol.upper()}
Gerado em: {timestamp}
"""
    
    def _generate_executive_summary(self, protocol: str, unified_data: Dict, risk_analysis: Dict) -> str:
        """Resumo executivo"""
        dune = unified_data.get("dune_metrics", {})
        coingecko = unified_data.get("coingecko_metrics", {})
        
        volume = dune.get("volume_24h_usd", 0)
        price_change = coingecko.get("price_change_24h_percent", 0)
        risk_level = risk_analysis.get("overall_risk_level", "Unknown")
        
        summary = f"""
📋 RESUMO EXECUTIVO
═══════════════════════════════════════════════════════════════════════════

{protocol.upper()} apresenta os seguintes indicadores principais:

• Volume de Trading (24h): ${volume:,.2f}
• Mudança de Preço (24h): {price_change:+.2f}%
• Nível de Risco: {risk_level}
• Liquidez: {unified_data.get('correlation_analysis', {}).get('liquidity_health', 'Unknown')}

Status Geral: O protocolo está operando normalmente com métricas {self._get_health_status(risk_analysis)}.
"""
        return summary
    
    def _generate_on_chain_analysis(self, unified_data: Dict) -> str:
        """Análise on-chain"""
        dune = unified_data.get("dune_metrics", {})
        
        return f"""
🔗 ANÁLISE ON-CHAIN (DADOS DO-CHAIN)
═══════════════════════════════════════════════════════════════════════════

Métricas de Atividade:
• Volume de Trading (24h): ${dune.get('volume_24h_usd', 0):,.2f}
• Número de Swaps: {dune.get('swap_count', 0):,}
• Traders Únicos: {dune.get('unique_traders', 0):,}

Métricas de Liquidez:
• Liquidez Total: ${dune.get('liquidity_usd', 0):,.2f}
• Fees Gerados (24h): ${dune.get('fees_24h_usd', 0):,.2f}
• Transações: {dune.get('transaction_count', 0):,}

Pares Principais:
{self._format_top_pairs(dune.get('top_pairs', []))}
"""
    
    def _generate_market_analysis(self, unified_data: Dict) -> str:
        """Análise de mercado"""
        coingecko = unified_data.get("coingecko_metrics", {})
        correlation = unified_data.get("correlation_analysis", {})
        
        return f"""
💰 ANÁLISE DE MERCADO (DADOS AGREGADOS)
═══════════════════════════════════════════════════════════════════════════

Preços e Market Cap:
• Market Cap: ${coingecko.get('market_cap_usd', 0):,.2f}
• Ranking: #{coingecko.get('market_cap_rank', 'N/A')}
• Volume 24h: ${coingecko.get('volume_24h_usd', 0):,.2f}

Mudanças de Preço:
• Mudança 24h: {coingecko.get('price_change_24h_percent', 0):+.2f}%
• ATH: ${coingecko.get('ath', 0):,.2f}
• ATL: ${coingecko.get('atl', 0):,.2f}

Análise Correlativa:
• Correlação Preço-Volume: {correlation.get('price_vs_volume_correlation', 0):.2f}
• Saúde de Liquidez: {correlation.get('liquidity_health', 'Unknown')}
• Taxa Volume On-Chain/Mercado: {correlation.get('on_chain_vs_market_volume_ratio', 0):.2f}%
"""
    
    def _generate_risk_assessment(self, risk_analysis: Dict) -> str:
        """Avaliação de riscos"""
        alerts = risk_analysis.get("alerts", [])
        recommendations = risk_analysis.get("recommendations", [])
        
        alerts_text = ""
        if alerts:
            alerts_text = "Alertas Detectados:\n"
            for alert in alerts:
                alerts_text += f"  [WARN]  [{alert.get('severity', 'unknown').upper()}] {alert.get('message', '')}\n"
        else:
            alerts_text = "[OK] Nenhum alerta critico detectado"
        
        return f"""
[WARN] AVALIACAO DE RISCOS
═══════════════════════════════════════════════════════════════════════════

Score de Risco: {risk_analysis.get('risk_score', 0):.1f}/10
Nível de Risco: {risk_analysis.get('overall_risk_level', 'Unknown')}

Análise Detalhada:
• Whale Risk: {risk_analysis.get('whale_risk', {}).get('status', 'unknown').upper()}
• Volume Risk: {risk_analysis.get('volume_risk', {}).get('status', 'unknown').upper()}
• Liquidity Risk: {risk_analysis.get('liquidity_risk', {}).get('status', 'unknown').upper()}
• Price Risk: {risk_analysis.get('price_risk', {}).get('status', 'unknown').upper()}

{alerts_text}
"""
    
    def _generate_anomalies_section(self, anomalies: List[Dict]) -> str:
        """Seção de anomalias detectadas"""
        if not anomalies:
            return """
[INFO] DETECCAO DE ANOMALIAS
═══════════════════════════════════════════════════════════════════════════

✅ Nenhuma anomalia significativa detectada.
"""
        
        anomalies_text = f"""
[INFO] DETECCAO DE ANOMALIAS
═══════════════════════════════════════════════════════════════════════════

{len(anomalies)} anomalia(s) detectada(s):
"""
        
        for i, anomaly in enumerate(anomalies, 1):
            severity = "[CRITICA]" if anomaly.get("severity", 0) >= 8 else "[MEDIA]" if anomaly.get("severity", 0) >= 5 else "[LEVE]"
            
            anomalies_text += f"""
{i}. {anomaly.get('anomaly_type', 'Unknown').upper()} - {severity}
   Severidade: {anomaly.get('severity', 0)}/10
   Descrição: {anomaly.get('description', 'N/A')}
"""
        
        return anomalies_text
    
    def _generate_llm_insights(
        self,
        protocol: str,
        unified_data: Dict[str, Any],
        risk_analysis: Dict[str, Any],
        anomalies: List[Dict]
    ) -> str:
        """
        Gera insights sofisticados com LLM
        Substitui a geração heurística de insights
        """
        if not self.use_llm or not self.llm:
            return None
        
        try:
            dune = unified_data.get("dune_metrics", {})
            coingecko = unified_data.get("coingecko_metrics", {})
            correlation = unified_data.get("correlation_analysis", {})
            
            anomalies_text = ""
            if anomalies:
                anomalies_text = f"\nAnomalias Detectadas ({len(anomalies)}):\n"
                for anom in anomalies:
                    anomalies_text += f"- {anom.get('anomaly_type', 'Unknown')}: {anom.get('description', '')}\n"
            
            prompt = f"""Você é um analista de mercado DeFi profissional.

Gere uma análise sofisticada e contextualizada para {protocol.upper()} em 3-4 parágrafos:

DADOS TÉCNICOS:
- Volume 24h: ${dune.get('volume_24h_usd', 0):,.0f}
- TVL: ${dune.get('liquidity_usd', 0):,.0f}
- Transações 24h: {dune.get('transaction_count', 0):,}
- Traders Únicos: {dune.get('unique_traders', 0):,}

DADOS DE MERCADO:
- Market Cap: ${coingecko.get('market_cap_usd', 0):,.0f}
- Market Rank: #{coingecko.get('market_cap_rank', 'N/A')}
- Preço Atual: ${coingecko.get('current_price', 0):,.4f}
- Mudança 24h: {coingecko.get('price_change_24h_percent', 0):+.2f}%
- ATH: ${coingecko.get('ath', 0):,.2f}
- ATL: ${coingecko.get('atl', 0):,.2f}

ANÁLISE DE RISCOS:
- Score de Risco: {risk_analysis.get('risk_score', 0):.1f}/10
- Nível: {risk_analysis.get('overall_risk_level', 'Unknown')}
- Volume Risk: {risk_analysis.get('volume_risk', {}).get('status', 'unknown')}
- Liquidity Health: {correlation.get('liquidity_health', 'Unknown')}
- Price Volatility: {coingecko.get('price_change_24h_percent', 0):.2f}%{anomalies_text}

TAREFA:
1. Análise Contextual: Por que o protocolo está neste estado AGORA? Há eventos macro ou on-chain relevantes?
2. Comparação: Como {protocol.upper()} se compara com peers (Uniswap, Curve, AAVE, etc)?
3. Tendências: Qual é a tendência? Momentum crescente ou decrescente?
4. Recomendações por Perfil:
   - Investidores Conservadores: Ação recomendada e por que
   - Traders Ativos: Estratégia recomendada
   - Fundos Institucionais: Considerações de due diligence

Seja profissional, conciso e baseado APENAS nos dados fornecidos.
Use tom semelhante ao Bloomberg/Reuters para financial reports."""

            response = self.llm.generate(prompt, max_tokens=1500)
            
            if not response:
                return None
            
            return f"""
[ANALISE] ANALISE PROFISSIONAL (Gerada com IA)
═══════════════════════════════════════════════════════════════════════════

{response}

[Análise gerada em {datetime.now().isoformat()} usando LLM {self.llm.model}]
"""
        
        except Exception as e:
            print(f"[Report Agent] [ERROR] Erro ao gerar insights LLM: {str(e)}")
            return None
    
        """Gera insights automáticos"""
        insights = []
        
        dune = unified_data.get("dune_metrics", {})
        coingecko = unified_data.get("coingecko_metrics", {})
        
        if dune.get("volume_24h_usd", 0) > 1_000_000_000:
            insights.append(f"[VOL] {protocol.upper()} esta operando com volume muito alto (> $1B em 24h)")
        
        if coingecko.get("price_change_24h_percent", 0) > 10:
            insights.append(f"[GAIN] Forte momentum de preco com ganho de {coingecko.get('price_change_24h_percent', 0):.1f}%")
        
        if coingecko.get("price_change_24h_percent", 0) < -10:
            insights.append(f"[LOSS] Pressao de venda com queda de {coingecko.get('price_change_24h_percent', 0):.1f}%")
        
        if unified_data.get("correlation_analysis", {}).get("liquidity_health") == "Poor":
            insights.append("[WARN] Liquidez esta em niveis preocupantes - considere cautela ao tradear volumes grandes")
        
        if risk_analysis.get("risk_score", 0) > 7:
            insights.append("[ERROR] Ambiente de alto risco - recomenda-se reduzir exposicao")
        
        if not insights:
            insights.append(f"[OK] {protocol.upper()} esta operando dentro de parametros normais")
        
        insights_text = "\n[INSIGHTS] INSIGHTS AUTOMATICOS\n═══════════════════════════════════════════════════════════════════════════\n"
        for insight in insights:
            insights_text += f"\n{insight}"
        
        return insights_text
    
    def _generate_recommendations(self, unified_data: Dict, risk_analysis: Dict) -> str:
        """Gera recomendações"""
        recommendations = risk_analysis.get("recommendations", [])
        
        rec_text = "\n[REC] RECOMENDACOES\n═══════════════════════════════════════════════════════════════════════════\n"
        
        for i, rec in enumerate(recommendations, 1):
            rec_text += f"\n{i}. {rec}"
        
        rec_text += "\n\n• Continuar monitorando métricas nos próximos dias"
        rec_text += "\n• Usar este relatório como base para decisões de trading"
        
        return rec_text
    
    def _generate_conclusion(self, protocol: str, unified_data: Dict) -> str:
        """Conclusão do relatório"""
        timestamp = unified_data.get("timestamp", "N/A")
        
        return f"""
[OK] CONCLUSAO
═══════════════════════════════════════════════════════════════════════════

Este relatório fornece uma análise abrangente de {protocol.upper()} combinando dados
on-chain (Dune Analytics) com dados agregados de mercado (CoinGecko).

As métricas apresentadas refletem a situação do protocolo em {timestamp}.

Para análises mais detalhadas ou atualizações em tempo real, recomenda-se
consultar os dashboards especializados nos seguintes endereços:

• Dune Analytics: https://dune.com
• CoinGecko: https://coingecko.com
• {protocol.upper()} Dashboard: https://dashboard.{protocol}.com

═══════════════════════════════════════════════════════════════════════════
Relatório gerado automaticamente pelo Multi-Agent DeFi Intelligence System
"""
    
    def _get_health_status(self, risk_analysis: Dict) -> str:
        """Retorna status de saúde em linguagem natural"""
        risk_level = risk_analysis.get("overall_risk_level", "Unknown")
        
        status_map = {
            "Low": "saudáveis",
            "Medium": "moderadas",
            "High": "preocupantes"
        }
        
        return status_map.get(risk_level, "desconhecidas")
    
    def _format_top_pairs(self, pairs: List) -> str:
        """Formata lista de pares principais"""
        if not pairs:
            return "  Nenhum par disponível"
        
        text = ""
        for i, pair in enumerate(pairs[:5], 1):
            if isinstance(pair, dict):
                text += f"  {i}. {pair.get('pair', 'N/A')} - Liquidez: ${pair.get('liquidity', 0):,.0f}\n"
        
        return text.strip() if text else "  Nenhum par disponível"
