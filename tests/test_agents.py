import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.query_agent import QueryAgent
from agents.risk_agent import RiskAgent
from agents.anomaly_agent import AnomalyAgent
from agents.report_agent import ReportAgent
from agents.visualization_agent import VisualizationAgent

def test_query_agent_initialization():
    """Testa inicialização do Query Agent"""
    agent = QueryAgent("test_key")
    assert agent is not None
    assert agent.dune is not None
    assert agent.coingecko is not None

def test_risk_agent_initialization():
    """Testa inicialização do Risk Agent"""
    agent = RiskAgent("test_key")
    assert agent is not None

def test_anomaly_agent_initialization():
    """Testa inicialização do Anomaly Agent"""
    agent = AnomalyAgent()
    assert agent is not None

def test_report_agent_initialization():
    """Testa inicialização do Report Agent"""
    agent = ReportAgent()
    assert agent is not None

def test_visualization_agent_initialization():
    """Testa inicialização do Visualization Agent"""
    agent = VisualizationAgent()
    assert agent is not None

def test_risk_agent_calculate_risk_score():
    """Testa cálculo de score de risco"""
    agent = RiskAgent()
    
    unified_data = {
        "dune_metrics": {"volume_24h_usd": 1_000_000_000},
        "coingecko_metrics": {"price_change_24h_percent": 5.0},
        "correlation_analysis": {"liquidity_health": "Good"}
    }
    
    score = agent._calculate_risk_score(unified_data)
    assert isinstance(score, float)
    assert 0 <= score <= 10

def test_query_agent_empty_analysis():
    """Testa análise vazia do Query Agent"""
    agent = QueryAgent("test_key")
    
    result = agent._get_empty_analysis("test_protocol")
    
    assert result["protocol"] == "test_protocol"
    assert "dune_metrics" in result
    assert "coingecko_metrics" in result
    assert "error" in result

def test_risk_agent_empty_analysis():
    """Testa análise vazia do Risk Agent"""
    agent = RiskAgent()
    
    result = agent._get_empty_analysis("test_protocol")
    
    assert result["protocol"] == "test_protocol"
    assert "risk_analysis" in result
    assert "error" in result

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
