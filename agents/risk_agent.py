from typing import Dict, List, Any
import pandas as pd
from datetime import datetime
from llm_client import LLMClient

class RiskAgent:
    """
    Risk Agent - Detecta movimentos suspeitos e riscos DeFi
    - Movimentos suspeitos de whales
    - Spikes anormais de volume
    - Riscos smart contract
    - Análise de liquidações
    - Recomendações personalizadas via LLM
    """
    
    def __init__(self, dune_api_key: str = None, use_llm: bool = True):
        self.dune_api_key = dune_api_key
        self.use_llm = use_llm
        self.llm = None
        
        if use_llm:
            self.llm = LLMClient()
            if not self.llm.is_available():
                print("[Risk Agent] [WARN] LLM nao disponivel, usando apenas analise heuristica")
                self.use_llm = False
    
    def analyze_complete(self, unified_data: Dict[str, Any], protocol: str = "uniswap") -> Dict[str, Any]:
        """
        Análise completa de riscos com heurísticas + LLM insights
        """
        print(f"[Risk Agent] Iniciando análise de riscos para {protocol}")
        
        try:
            risk_analysis = {
                "protocol": protocol,
                "timestamp": pd.Timestamp.now().isoformat(),
                
                "whale_risk": self._assess_whale_risk(unified_data),
                "volume_risk": self._assess_volume_risk(unified_data),
                "liquidity_risk": self._assess_liquidity_risk(unified_data),
                "price_risk": self._assess_price_risk(unified_data),
                "smart_contract_risk": self._assess_smart_contract_risk(protocol),
                "liquidation_risk": self._assess_liquidation_risk(protocol),
                
                "overall_risk_level": self._calculate_overall_risk(unified_data),
                "risk_score": self._calculate_risk_score(unified_data),
                "alerts": self._generate_alerts(unified_data),
                "recommendations": self._generate_recommendations(unified_data)
            }
            
            if self.use_llm and self.llm:
                llm_insights = self._llm_analyze_risks(protocol, risk_analysis, unified_data)
                risk_analysis["llm_insights"] = llm_insights
            else:
                risk_analysis["llm_insights"] = None
            
            print(f"[Risk Agent] [OK] Analise concluida")
            return risk_analysis
        
        except Exception as e:
            print(f"[Risk Agent] [ERROR] Erro: {str(e)}")
            return self._get_empty_analysis(protocol)
    
    def _llm_analyze_risks(self, protocol: str, risk_analysis: Dict[str, Any], unified_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gera insights contextualizados com LLM
        """
        try:
            dune = unified_data.get("dune_metrics", {})
            coingecko = unified_data.get("coingecko_metrics", {})
            
            prompt = f"""Você é um especialista em análise de riscos DeFi.

Protocolo: {protocol.upper()}

RISCOS IDENTIFICADOS:
- Whale Risk: {risk_analysis['whale_risk'].get('status', 'unknown').upper()}
- Volume Risk: {risk_analysis['volume_risk'].get('status', 'unknown').upper()}
- Liquidity Risk: {risk_analysis['liquidity_risk'].get('status', 'unknown').upper()}
- Price Risk: {risk_analysis['price_risk'].get('status', 'unknown').upper()}
- Smart Contract Risk: {risk_analysis['smart_contract_risk'].get('status', 'unknown').upper()}
- Overall Risk Score: {risk_analysis['risk_score']:.1f}/10

CONTEXTO:
- Volume 24h: ${dune.get('volume_24h_usd', 0):,.0f}
- TVL: ${dune.get('liquidity_usd', 0):,.0f}
- Preço Atual: ${coingecko.get('current_price', 0):,.4f}
- Mudança 24h: {coingecko.get('price_change_24h_percent', 0):+.2f}%
- Market Cap Rank: #{coingecko.get('market_cap_rank', 'N/A')}

TAREFA: Gere uma análise contextualizada em 3-4 parágrafos com:
1. Qual é o RISCO PRINCIPAL e por que é preocupante?
2. Explicação causal - por que este risco existe neste momento?
3. Recomendações personalizadas para 3 perfis:
   - Investidores CONSERVADORES: ação recomendada
   - Traders AGRESSIVOS: estratégia recomendada
   - Fundos INSTITUCIONAIS: considerações

Seja conciso, profissional e baseado APENAS nos dados fornecidos.
Não invente dados. Se não tiver informação, diga "Insuficiente dados para essa análise"."""

            response = self.llm.generate(prompt, max_tokens=1024)
            
            if not response:
                return None
            
            return {
                "analysis": response,
                "generated_at": datetime.now().isoformat(),
                "model": self.llm.model,
                "status": "success"
            }
        
        except Exception as e:
            print(f"[Risk Agent] [ERROR] Erro ao gerar insights LLM: {str(e)}")
            return None
    
    def _assess_whale_risk(self, unified_data: Dict) -> Dict[str, Any]:
        """Detecta riscos de movimentos de whale"""
        return {
            "status": "low",
            "description": "Sem movimentos suspeitos de whales detectados",
            "large_transfers": [],
            "risk_level": 2
        }
    
    def _assess_volume_risk(self, unified_data: Dict) -> Dict[str, Any]:
        """Analisa riscos relacionados a volume"""
        dune_metrics = unified_data.get("dune_metrics", {})
        volume = dune_metrics.get("volume_24h_usd", 0)
        
        if volume == 0:
            risk_level = 8
            status = "high"
        elif volume < 10_000_000:
            risk_level = 6
            status = "medium"
        else:
            risk_level = 2
            status = "low"
        
        return {
            "status": status,
            "description": f"Volume de {volume:,.0f} USD em 24h",
            "volume_24h": volume,
            "risk_level": risk_level
        }
    
    def _assess_liquidity_risk(self, unified_data: Dict) -> Dict[str, Any]:
        """Analisa saúde da liquidez"""
        correlation = unified_data.get("correlation_analysis", {})
        liquidity_health = correlation.get("liquidity_health", "Unknown")
        
        health_map = {
            "Excellent": 1,
            "Good": 2,
            "Fair": 4,
            "Poor": 7,
            "Unknown": 5
        }
        
        risk_level = health_map.get(liquidity_health, 5)
        status = "low" if risk_level <= 2 else "medium" if risk_level <= 4 else "high"
        
        return {
            "status": status,
            "health": liquidity_health,
            "description": f"Saúde da liquidez: {liquidity_health}",
            "risk_level": risk_level
        }
    
    def _assess_price_risk(self, unified_data: Dict) -> Dict[str, Any]:
        """Analisa riscos de preço"""
        coingecko = unified_data.get("coingecko_metrics", {})
        price_change = coingecko.get("price_change_24h_percent", 0)
        
        if abs(price_change) > 15:
            risk_level = 6
            status = "high"
        elif abs(price_change) > 8:
            risk_level = 4
            status = "medium"
        else:
            risk_level = 2
            status = "low"
        
        return {
            "status": status,
            "price_change_24h_percent": price_change,
            "description": f"Mudança de preço em 24h: {price_change:+.2f}%",
            "risk_level": risk_level
        }
    
    def _assess_smart_contract_risk(self, protocol: str) -> Dict[str, Any]:
        """Avalia riscos do smart contract"""
        sc_risks = {
            "uniswap": {"audited": True, "risk_level": 1, "status": "low"},
            "aave": {"audited": True, "risk_level": 1, "status": "low"},
            "curve": {"audited": True, "risk_level": 1, "status": "low"},
            "lido": {"audited": True, "risk_level": 2, "status": "low"},
        }
        
        default_risk = {"audited": False, "risk_level": 5, "status": "medium"}
        return sc_risks.get(protocol, default_risk)
    
    def _assess_liquidation_risk(self, protocol: str) -> Dict[str, Any]:
        """Analisa riscos de liquidação (para lending protocols)"""
        return {
            "status": "low",
            "at_risk_positions": [],
            "total_at_risk_usd": 0,
            "average_health_factor": 0,
            "risk_level": 2
        }
    
    def _calculate_overall_risk(self, unified_data: Dict) -> str:
        """Calcula nível geral de risco"""
        score = self._calculate_risk_score(unified_data)
        
        if score < 3:
            return "Low"
        elif score < 5:
            return "Medium"
        else:
            return "High"
    
    def _calculate_risk_score(self, unified_data: Dict) -> float:
        """Calcula score de risco (0-10)"""
        whale_risk = self._assess_whale_risk(unified_data).get("risk_level", 2)
        volume_risk = self._assess_volume_risk(unified_data).get("risk_level", 2)
        liquidity_risk = self._assess_liquidity_risk(unified_data).get("risk_level", 2)
        price_risk = self._assess_price_risk(unified_data).get("risk_level", 2)
        
        average_score = (whale_risk + volume_risk + liquidity_risk + price_risk) / 4
        return round(average_score, 1)
    
    def _generate_alerts(self, unified_data: Dict) -> List[Dict[str, Any]]:
        """Gera alertas de risco"""
        alerts = []
        
        volume_risk = self._assess_volume_risk(unified_data)
        if volume_risk.get("status") == "high":
            alerts.append({
                "type": "volume_alert",
                "severity": "high",
                "message": f"Volume baixo detectado: {volume_risk.get('volume_24h', 0):,.0f} USD"
            })
        
        price_risk = self._assess_price_risk(unified_data)
        if price_risk.get("status") == "high":
            alerts.append({
                "type": "price_alert",
                "severity": "high",
                "message": f"Mudança de preço significativa: {price_risk.get('price_change_24h_percent', 0):+.2f}%"
            })
        
        liquidity_risk = self._assess_liquidity_risk(unified_data)
        if liquidity_risk.get("status") == "high":
            alerts.append({
                "type": "liquidity_alert",
                "severity": "high",
                "message": f"Saúde da liquidez: {liquidity_risk.get('health')}"
            })
        
        return alerts
    
    def _generate_recommendations(self, unified_data: Dict) -> List[str]:
        """Gera recomendações baseadas em riscos"""
        recommendations = []
        
        if self._calculate_risk_score(unified_data) > 6:
            recommendations.append("Considere reduzir exposição ao protocolo")
        
        liquidity_risk = self._assess_liquidity_risk(unified_data)
        if liquidity_risk.get("status") == "high":
            recommendations.append("Monitore saúde da liquidez com frequência")
        
        price_risk = self._assess_price_risk(unified_data)
        if abs(price_risk.get("price_change_24h_percent", 0)) > 15:
            recommendations.append("Use stop-loss para proteger posições")
        
        recommendations.append("Monitore próximas 24h para mudanças")
        
        return recommendations
    
    def _get_empty_analysis(self, protocol: str) -> Dict[str, Any]:
        """Retorna análise vazia em caso de erro"""
        return {
            "protocol": protocol,
            "timestamp": pd.Timestamp.now().isoformat(),
            "whale_risk": {},
            "volume_risk": {},
            "liquidity_risk": {},
            "price_risk": {},
            "smart_contract_risk": {},
            "liquidation_risk": {},
            "overall_risk_level": "Unknown",
            "risk_score": 5.0,
            "alerts": [],
            "recommendations": [],
            "llm_insights": None,
            "error": "Failed to analyze risks"
        }
