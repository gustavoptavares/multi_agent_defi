from typing import Dict, List, Any
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
import json
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import io
from pathlib import Path

class VisualizationAgent:
    """
    Visualization Agent - Cria gráficos Plotly e gerencia visualizações
    """
    
    def __init__(self):
        self.charts = []
    
    def generate_all_charts(self, protocol: str, unified_data: Dict[str, Any], anomalies: List[Dict]) -> List[Dict]:
        """
        Gera todos os gráficos necessários
        """
        print(f"[Visualization Agent] Gerando gráficos para {protocol}")
        
        charts = []
        
        try:
            # 1. Gráfico de Volume
            volume_chart = self._create_volume_chart(protocol, unified_data)
            if volume_chart:
                charts.append(volume_chart)
            
            # 2. Gráfico de Preço
            price_chart = self._create_price_chart(protocol, unified_data)
            if price_chart:
                charts.append(price_chart)
            
            # 3. Gráfico de Correlação
            correlation_chart = self._create_correlation_chart(protocol, unified_data)
            if correlation_chart:
                charts.append(correlation_chart)
            
            # 4. Gráfico de Liquidez
            liquidity_chart = self._create_liquidity_chart(protocol, unified_data)
            if liquidity_chart:
                charts.append(liquidity_chart)
            
            # 5. Gráfico de Riscos
            risk_chart = self._create_risk_gauge_chart(protocol, unified_data)
            if risk_chart:
                charts.append(risk_chart)
            
            # 6. Gráfico de Anomalias
            if anomalies:
                anomaly_chart = self._create_anomalies_chart(protocol, anomalies)
                if anomaly_chart:
                    charts.append(anomaly_chart)
            
            print(f"[Visualization Agent] ✅ {len(charts)} gráficos gerados")
            return charts
        
        except Exception as e:
            print(f"[Visualization Agent] ❌ Erro ao gerar gráficos: {str(e)}")
            return []
    
    def _create_volume_chart(self, protocol: str, unified_data: Dict) -> Dict[str, Any]:
        """Cria gráfico de volume"""
        dune = unified_data.get("dune_metrics", {})
        volume = dune.get("volume_24h_usd", 0)
        
        fig = go.Figure(data=[
            go.Bar(
                x=["Volume 24h"],
                y=[volume],
                marker=dict(color='rgba(99, 110, 250, 0.8)'),
                text=[f"${volume/1e9:.2f}B" if volume > 1e9 else f"${volume/1e6:.2f}M"],
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title=f"Volume de Trading - {protocol.upper()} (24h)",
            yaxis_title="Volume (USD)",
            showlegend=False,
            height=400,
            template="plotly_white"
        )
        
        return {
            "name": "volume_chart",
            "title": "Volume de Trading 24h",
            "figure": fig.to_html(div_id="volume-chart", include_plotlyjs='cdn'),
            "plotly_fig": fig
        }
    
    def _create_price_chart(self, protocol: str, unified_data: Dict) -> Dict[str, Any]:
        """Cria gráfico de preço histórico"""
        price_history = unified_data.get("historical_data", {}).get("price_history_7d", [])
        
        if not price_history or len(price_history) < 2:
            return None
        
        timestamps = [datetime.fromtimestamp(p[0]/1000).strftime('%Y-%m-%d') for p in price_history]
        prices = [p[1] for p in price_history]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=prices,
            mode='lines+markers',
            line=dict(color='rgba(0, 200, 100, 0.8)', width=2),
            fill='tozeroy',
            name='Preço'
        ))
        
        fig.update_layout(
            title=f"Histórico de Preço - {protocol.upper()} (7 dias)",
            xaxis_title="Data",
            yaxis_title="Preço (USD)",
            height=400,
            template="plotly_white"
        )
        
        return {
            "name": "price_chart",
            "title": "Histórico de Preço 7 dias",
            "figure": fig.to_html(div_id="price-chart", include_plotlyjs='cdn'),
            "plotly_fig": fig
        }
    
    def _create_correlation_chart(self, protocol: str, unified_data: Dict) -> Dict[str, Any]:
        """Cria gráfico de correlação preço-volume"""
        correlation = unified_data.get("correlation_analysis", {}).get("price_vs_volume_correlation", 0)
        
        fig = go.Figure(data=[
            go.Indicator(
                mode="gauge+number",
                value=correlation,
                title={'text': "Correlação Preço-Volume"},
                domain={'x': [0, 1], 'y': [0, 1]},
                gauge={
                    'axis': {'range': [-1, 1]},
                    'bar': {'color': "rgba(99, 110, 250, 0.8)"},
                    'steps': [
                        {'range': [-1, -0.5], 'color': "rgba(255, 0, 0, 0.2)"},
                        {'range': [-0.5, 0], 'color': "rgba(255, 165, 0, 0.2)"},
                        {'range': [0, 0.5], 'color': "rgba(255, 255, 0, 0.2)"},
                        {'range': [0.5, 1], 'color': "rgba(0, 128, 0, 0.2)"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 0
                    }
                }
            )
        ])
        
        fig.update_layout(height=400, template="plotly_white")
        
        return {
            "name": "correlation_chart",
            "title": "Correlação Preço-Volume",
            "figure": fig.to_html(div_id="correlation-chart", include_plotlyjs='cdn'),
            "plotly_fig": fig
        }
    
    def _create_liquidity_chart(self, protocol: str, unified_data: Dict) -> Dict[str, Any]:
        """Cria gráfico de saúde de liquidez"""
        liquidity_health = unified_data.get("correlation_analysis", {}).get("liquidity_health", "Unknown")
        dune = unified_data.get("dune_metrics", {})
        
        health_colors = {
            "Excellent": "rgba(0, 200, 100, 0.8)",
            "Good": "rgba(100, 200, 100, 0.8)",
            "Fair": "rgba(255, 200, 0, 0.8)",
            "Poor": "rgba(255, 0, 0, 0.8)",
            "Unknown": "rgba(128, 128, 128, 0.8)"
        }
        
        color = health_colors.get(liquidity_health, "rgba(128, 128, 128, 0.8)")
        
        fig = go.Figure(data=[
            go.Bar(
                x=["Saúde de Liquidez"],
                y=[1],
                marker=dict(color=color),
                text=[liquidity_health],
                textposition='inside',
                textfont=dict(color='white', size=16)
            )
        ])
        
        fig.update_layout(
            title=f"Saúde de Liquidez - {protocol.upper()}",
            yaxis=dict(range=[0, 1], showticklabels=False),
            showlegend=False,
            height=300,
            template="plotly_white"
        )
        
        return {
            "name": "liquidity_chart",
            "title": "Saúde de Liquidez",
            "figure": fig.to_html(div_id="liquidity-chart", include_plotlyjs='cdn'),
            "plotly_fig": fig
        }
    
    def _create_risk_gauge_chart(self, protocol: str, unified_data: Dict) -> Dict[str, Any]:
        """Cria gráfico de gauge de risco"""
        derived_metrics = unified_data.get("derived_metrics", {})
        
        dune = unified_data.get("dune_metrics", {})
        coingecko = unified_data.get("coingecko_metrics", {})
        
        if dune.get("volume_24h_usd", 0) == 0:
            risk_score = 8
        elif dune.get("volume_24h_usd", 0) < 10_000_000:
            risk_score = 6
        else:
            risk_score = 3
        
        fig = go.Figure(data=[
            go.Indicator(
                mode="gauge+number",
                value=risk_score,
                title={'text': "Score de Risco"},
                domain={'x': [0, 1], 'y': [0, 1]},
                gauge={
                    'axis': {'range': [0, 10]},
                    'bar': {'color': "rgba(255, 100, 100, 0.8)"},
                    'steps': [
                        {'range': [0, 3], 'color': "rgba(0, 200, 100, 0.2)"},
                        {'range': [3, 6], 'color': "rgba(255, 200, 0, 0.2)"},
                        {'range': [6, 10], 'color': "rgba(255, 0, 0, 0.2)"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 5
                    }
                }
            )
        ])
        
        fig.update_layout(height=400, template="plotly_white")
        
        return {
            "name": "risk_gauge",
            "title": "Score de Risco",
            "figure": fig.to_html(div_id="risk-gauge", include_plotlyjs='cdn'),
            "plotly_fig": fig
        }
    
    def _create_anomalies_chart(self, protocol: str, anomalies: List[Dict]) -> Dict[str, Any]:
        """Cria gráfico de anomalias detectadas"""
        if not anomalies:
            return None
        
        anomaly_types = [a.get("anomaly_type", "Unknown") for a in anomalies]
        severities = [a.get("severity", 0) for a in anomalies]
        
        fig = go.Figure(data=[
            go.Bar(
                x=anomaly_types,
                y=severities,
                marker=dict(color=severities, colorscale='Reds', showscale=True),
                text=severities,
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title=f"Anomalias Detectadas - {protocol.upper()}",
            xaxis_title="Tipo de Anomalia",
            yaxis_title="Severidade (0-10)",
            height=400,
            template="plotly_white",
            showlegend=False
        )
        
        return {
            "name": "anomalies_chart",
            "title": "Anomalias Detectadas",
            "figure": fig.to_html(div_id="anomalies-chart", include_plotlyjs='cdn'),
            "plotly_fig": fig
        }
    
    def export_to_pdf(
        self,
        protocol: str,
        report: str,
        charts: List[Dict],
        unified_data: Dict,
        anomalies: List[Dict],
        risk_analysis: Dict
    ) -> str:
        """
        Exporta análise completa para PDF com gráficos e relatório
        """
        print(f"[Visualization Agent] Gerando PDF para {protocol}")
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_dir = "reports"
            Path(pdf_dir).mkdir(exist_ok=True)
            pdf_filename = f"{pdf_dir}/DeFi_Report_{protocol}_{timestamp}.pdf"
            
            doc = SimpleDocTemplate(pdf_filename, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F77B4'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#2CA02C'),
                spaceAfter=12,
                spaceBefore=12
            )
            
            elements.append(Paragraph(f"DeFi Intelligence Report - {protocol.upper()}", title_style))
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            elements.append(Paragraph("RELATÓRIO EXECUTIVO", heading_style))
            report_lines = report.split('\n')[:50]
            for line in report_lines:
                if line.strip() and len(line) > 0:
                    safe_line = line[:150]
                    elements.append(Paragraph(safe_line, styles['Normal']))
            
            elements.append(Spacer(1, 0.2*inch))
            
            risk_score = risk_analysis.get("risk_score", 0)
            risk_level = risk_analysis.get("overall_risk_level", "Unknown")
            elements.append(Paragraph("ANÁLISE DE RISCOS", heading_style))
            elements.append(Paragraph(f"Score de Risco: {risk_score:.1f}/10 ({risk_level})", styles['Normal']))
            
            alerts = risk_analysis.get("alerts", [])
            if alerts:
                elements.append(Spacer(1, 0.1*inch))
                elements.append(Paragraph("Alertas Críticos:", styles['Heading3']))
                for alert in alerts[:5]:
                    msg = f"[{alert.get('severity', 'INFO').upper()}] {alert.get('message', 'N/A')}"
                    elements.append(Paragraph(msg, styles['Normal']))
            
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(f"Anomalias Detectadas: {len(anomalies)}", styles['Normal']))
             
            if anomalies:
                for anomaly in anomalies[:3]:
                    anomaly_type = anomaly.get("anomaly_type", "Unknown")
                    severity = anomaly.get("severity", 0)
                    elements.append(Paragraph(f"• {anomaly_type} (Severidade: {severity})", styles['Normal']))
            
            recommendations = risk_analysis.get('recommendations', [])
            if recommendations:
                elements.append(PageBreak())
                elements.append(Paragraph("[REC] RECOMENDACOES DETALHADAS", heading_style))
                elements.append(Spacer(1, 0.2*inch))
                
                for i, rec in enumerate(recommendations, 1):
                    rec_paragraph = f"<b>{i}. {rec}</b>"
                    elements.append(Paragraph(rec_paragraph, styles['Normal']))
                    elements.append(Spacer(1, 0.1*inch))
                
                elements.append(Spacer(1, 0.2*inch))
            
            llm_insights = risk_analysis.get('llm_insights', {})
            if llm_insights and llm_insights.get('analysis'):
                elements.append(PageBreak())
                elements.append(Paragraph("[ANALISE] ANALISE PROFISSIONAL (IA)", heading_style))
                elements.append(Spacer(1, 0.2*inch))
                
                analysis_text = llm_insights.get('analysis', '')
                for line in analysis_text.split('\n'):
                    if line.strip():
                        elements.append(Paragraph(line, styles['Normal']))
                        elements.append(Spacer(1, 0.1*inch))
                
                if llm_insights.get('model'):
                    model_info = f"<i>Analise gerada com: {llm_insights.get('model')}</i>"
                    elements.append(Paragraph(model_info, styles['Normal']))
                
                elements.append(Spacer(1, 0.2*inch))
            
            if charts and len(charts) > 0:
                elements.append(PageBreak())
                elements.append(Paragraph("GRÁFICOS ANALÍTICOS", heading_style))
                elements.append(Spacer(1, 0.2*inch))
                
                for idx, chart in enumerate(charts):
                    try:
                        chart_title = chart.get("title", f"Gráfico {idx+1}")
                        elements.append(Paragraph(chart_title, styles['Heading3']))
                        
                        chart_image_path = self._convert_chart_to_image(chart, idx)
                        
                        if chart_image_path and os.path.exists(chart_image_path):
                            try:
                                img = Image(chart_image_path, width=6.5*inch, height=3.5*inch)
                                elements.append(img)
                                elements.append(Spacer(1, 0.3*inch))
                                print(f"[Visualization Agent] [OK] Gráfico {idx+1} adicionado ao PDF")
                            except Exception as e:
                                print(f"[Visualization Agent] Aviso: Erro ao adicionar imagem: {str(e)}")
                                elements.append(Paragraph(f"[Gráfico {idx+1} não pôde ser incluído]", styles['Normal']))
                        else:
                            elements.append(Paragraph(f"[Gráfico não gerado - verifique kaleido]", styles['Normal']))
                        
                        elements.append(Spacer(1, 0.2*inch))
                    
                    except Exception as e:
                        print(f"[Visualization Agent] Aviso ao processar gráfico {idx}: {str(e)}")
                        elements.append(Paragraph(f"[Erro ao incluir gráfico {idx}]", styles['Normal']))
            
            doc.build(elements)
            print(f"[Visualization Agent] ✅ PDF salvo com sucesso: {pdf_filename}")
            return pdf_filename
        
        except Exception as e:
            print(f"[Visualization Agent] ❌ Erro ao exportar PDF: {str(e)}")
            import traceback
            traceback.print_exc()
            return ""
    
    def _convert_chart_to_image(self, chart: Dict, idx: int) -> str:
        """
        Converte gráfico Plotly em imagem PNG usando kaleido
        """
        try:
            import plotly.io as pio
            
            temp_dir = "temp_charts"
            Path(temp_dir).mkdir(exist_ok=True)
            
            plotly_fig = chart.get("plotly_fig")
            if not plotly_fig:
                print(f"[Visualization Agent] Aviso: plotly_fig não encontrado para gráfico {idx}")
                return None
            
            temp_file = f"{temp_dir}/chart_{idx}_{int(datetime.now().timestamp())}.png"
            
            pio.write_image(plotly_fig, temp_file, width=1300, height=700, scale=1)
            print(f"[Visualization Agent] ✅ Gráfico {idx} convertido para PNG: {temp_file}")
            return temp_file
        
        except ImportError:
            print(f"[Visualization Agent] Aviso: kaleido não instalado. Instale com: pip install kaleido")
            return None
        except Exception as e:
            print(f"[Visualization Agent] Erro ao converter gráfico {idx}: {str(e)}")
            return None
