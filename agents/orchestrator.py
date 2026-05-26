from typing import TypedDict, Dict, List, Any
from langgraph.graph import StateGraph
import os
from .query_agent import QueryAgent
from .risk_agent import RiskAgent
from .anomaly_agent import AnomalyAgent
from .report_agent import ReportAgent
from .visualization_agent import VisualizationAgent
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GraphState(TypedDict):
    """Estado compartilhado entre todos os agentes"""
    question: str
    protocol: str
    unified_data: Dict[str, Any]
    anomalies: List[Dict]
    risk_analysis: Dict
    report: str
    charts: list
    pdf_file: str

class DEFIOrchestratorSystem:
    """
    Orquestrador LangGraph para o sistema Multi-Agent DeFi Intelligence
    """
    
    def __init__(self, dune_api_key: str, coingecko_api_key: str = None):
        self.dune_api_key = dune_api_key
        self.coingecko_api_key = coingecko_api_key
        
        self.query_agent = QueryAgent(dune_api_key, coingecko_api_key)
        self.risk_agent = RiskAgent(dune_api_key)
        self.anomaly_agent = AnomalyAgent()
        self.report_agent = ReportAgent()
        self.visualization_agent = VisualizationAgent()
        
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
    
    def _build_workflow(self):
        """Constrói o workflow LangGraph"""
        workflow = StateGraph(GraphState)
        
        workflow.add_node("query_agent", self._query_agent_node)
        workflow.add_node("risk_agent", self._risk_agent_node)
        workflow.add_node("anomaly_agent", self._anomaly_agent_node)
        workflow.add_node("report_agent", self._report_agent_node)
        workflow.add_node("visualization_agent", self._visualization_agent_node)
        workflow.add_node("pdf_export", self._pdf_export_node)
        
        workflow.set_entry_point("query_agent")
        workflow.add_edge("query_agent", "risk_agent")
        workflow.add_edge("risk_agent", "anomaly_agent")
        workflow.add_edge("anomaly_agent", "report_agent")
        workflow.add_edge("report_agent", "visualization_agent")
        workflow.add_edge("visualization_agent", "pdf_export")
        
        return workflow
    
    def _query_agent_node(self, state: GraphState) -> GraphState:
        """Node 1: Query Agent com rastreamento"""
        print("\n" + "="*80)
        print("[Query Agent] Iniciando busca de dados...")
        print("="*80)
        
        try:
            unified_data = self.query_agent.analyze_protocol_complete(
                protocol=state["protocol"]
            )
            state["unified_data"] = unified_data
            print("[Query Agent] [OK] Dados coletados com sucesso")
        except Exception as e:
            logger.error(f"[Query Agent] Erro: {str(e)}", exc_info=True)
            state["unified_data"] = {}
        
        return state
    
    def _risk_agent_node(self, state: GraphState) -> GraphState:
        """Node 2: Risk Agent com rastreamento"""
        print("\n" + "="*80)
        print("[Risk Agent] Analisando riscos...")
        print("="*80)
        
        try:
            analysis = self.risk_agent.analyze_complete(
                unified_data=state["unified_data"],
                protocol=state["protocol"]
            )
            state["risk_analysis"] = analysis
            print("[Risk Agent] [OK] Analise de riscos concluida")
        except Exception as e:
            logger.error(f"[Risk Agent] Erro: {str(e)}", exc_info=True)
            state["risk_analysis"] = {}
        
        return state
    
    def _anomaly_agent_node(self, state: GraphState) -> GraphState:
        """Node 3: Anomaly Agent com rastreamento"""
        print("\n" + "="*80)
        print("[Anomaly Agent] Detectando anomalias...")
        print("="*80)
        
        try:
            anomalies = self.anomaly_agent.detect_all_anomalies(
                protocol=state["protocol"],
                unified_data=state["unified_data"]
            )
            state["anomalies"] = anomalies
            print(f"[Anomaly Agent] [OK] {len(anomalies)} anomalias detectadas")
        except Exception as e:
            logger.error(f"[Anomaly Agent] Erro: {str(e)}", exc_info=True)
            state["anomalies"] = []
        
        return state
    
    def _report_agent_node(self, state: GraphState) -> GraphState:
        """Node 4: Report Agent com rastreamento"""
        print("\n" + "="*80)
        print("[Report Agent] Gerando relatorio...")
        print("="*80)
        
        try:
            report = self.report_agent.generate_comprehensive(
                question=state["question"],
                protocol=state["protocol"],
                unified_data=state["unified_data"],
                risk_analysis=state["risk_analysis"],
                anomalies=state["anomalies"]
            )
            state["report"] = report
            print("[Report Agent] [OK] Relatorio gerado com sucesso")
        except Exception as e:
            logger.error(f"[Report Agent] Erro: {str(e)}", exc_info=True)
            state["report"] = f"Erro ao gerar relatorio: {str(e)}"
        
        return state
    
    def _visualization_agent_node(self, state: GraphState) -> GraphState:
        """Node 5: Visualization Agent com rastreamento"""
        print("\n" + "="*80)
        print("[Visualization Agent] Gerando graficos...")
        print("="*80)
        
        try:
            charts = self.visualization_agent.generate_all_charts(
                protocol=state["protocol"],
                unified_data=state["unified_data"],
                anomalies=state["anomalies"]
            )
            state["charts"] = charts
            print(f"[Visualization Agent] [OK] {len(charts)} graficos gerados")
        except Exception as e:
            logger.error(f"[Visualization Agent] Erro: {str(e)}", exc_info=True)
            state["charts"] = []
        
        return state
    
    def _pdf_export_node(self, state: GraphState) -> GraphState:
        """Node 6: PDF Export com rastreamento"""
        print("\n" + "="*80)
        print("[PDF Export] Gerando PDF...")
        print("="*80)
        
        try:
            pdf_file = self.visualization_agent.export_to_pdf(
                protocol=state["protocol"],
                report=state["report"],
                charts=state["charts"],
                unified_data=state["unified_data"],
                anomalies=state["anomalies"],
                risk_analysis=state["risk_analysis"]
            )
            state["pdf_file"] = pdf_file
            print(f"[PDF Export] [OK] Arquivo salvo: {pdf_file}")
        except Exception as e:
            logger.error(f"[PDF Export] Erro: {str(e)}", exc_info=True)
            state["pdf_file"] = ""
        
        return state
    
    def run_full_analysis(self, question: str, protocol: str = "uniswap") -> Dict[str, Any]:
        """
        Executa análise completa com orquestração de todos os agentes
        """
        print("\n" + "="*80)
        print("INICIANDO ANALISE COMPLETA MULTI-AGENTE")
        print("="*80)
        print(f"Pergunta: {question}")
        print(f"Protocolo: {protocol.upper()}")
        print("="*80)
        
        result = self.app.invoke(
            {
                "question": question,
                "protocol": protocol,
                "unified_data": {},
                "anomalies": [],
                "risk_analysis": {},
                "report": "",
                "charts": [],
                "pdf_file": ""
            }
        )
        
        print("\n" + "="*80)
        print("ANALISE CONCLUIDA COM SUCESSO")
        print("="*80)
        
        return result

def run_defi_analysis(question: str, protocol: str = "uniswap"):
    """
    Função helper para executar análise
    """
    dune_api_key = os.getenv("DUNE_API_KEY", "demo_key")
    coingecko_api_key = os.getenv("COINGECKO_API_KEY")
    
    orchestrator = DEFIOrchestratorSystem(dune_api_key, coingecko_api_key)
    return orchestrator.run_full_analysis(question, protocol)
