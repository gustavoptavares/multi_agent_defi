#!/usr/bin/env python3
"""
Multi-Agent DeFi Intelligence System - Main Entry Point
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

from agents.orchestrator import run_defi_analysis
from app.config import get_config

def main():
    """Main entry point para análise de linha de comando"""
    
    config = get_config()
    
    if not config.DUNE_API_KEY:
        print("❌ DUNE_API_KEY não está configurada!")
        print("Por favor, crie um arquivo .env com suas chaves de API")
        sys.exit(1)
    
    print("\n" + "="*80)
    print("🚀 Multi-Agent DeFi Intelligence System")
    print("="*80)
    
    question = "Qual é o status atual do protocolo?"
    protocol = "uniswap"
    
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
    
    if len(sys.argv) > 2:
        protocol = sys.argv[-1]
    
    result = run_defi_analysis(question, protocol)
    
    print("\n" + "="*80)
    print("RESULTADO DA ANÁLISE")
    print("="*80)
    
    report = result.get("report", "Nenhum relatório disponível")
    print(report)
    
    risk_score = result.get("risk_analysis", {}).get("risk_score", 0)
    print(f"\n📊 Score de Risco: {risk_score:.1f}/10")
    
    anomalies = result.get("anomalies", [])
    print(f"🔎 Anomalias Detectadas: {len(anomalies)}")
    
    print("\n" + "="*80)
    print("✅ Análise concluída!")
    print("="*80)

if __name__ == "__main__":
    main()
