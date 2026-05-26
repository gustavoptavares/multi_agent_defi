from typing import Dict, List, Any
import pandas as pd
import numpy as np
from tools.dune_tool import DuneTool
from tools.coingecko_tool import CoinGeckoTool
from utils.data_source_tracker import get_tracker

class QueryAgent:
    """
    Query Agent com acesso às duas APIs simultaneamente.
    Todos os agentes receberão dados combinados de Dune + CoinGecko.
    """
    
    def __init__(self, dune_api_key: str, coingecko_api_key: str = None):
        self.dune = DuneTool(dune_api_key)
        self.coingecko = CoinGeckoTool(coingecko_api_key)
    
    def analyze_protocol_complete(self, protocol: str = "uniswap") -> Dict[str, Any]:
        """
        Análise COMPLETA combinando Dune (on-chain) + CoinGecko (preços)
        
        Retorna estrutura unificada que TODOS os agentes usarão
        """
        tracker = get_tracker()
        tracker.reset()
        
        print(f"[Query Agent] Iniciando analise completa para {protocol}")
        
        try:
            print(f"[Query Agent] Buscando dados on-chain da Dune...")
            dune_volume = self._get_dune_volume(protocol)
            dune_liquidity = self._get_dune_liquidity(protocol)
            dune_fees = self._get_dune_fees(protocol)
            dune_transactions = self._get_dune_transactions(protocol)
            
            print(f"[Query Agent] Buscando dados de mercado do CoinGecko...")
            coingecko_prices = self._get_coingecko_prices(protocol)
            coingecko_market = self._get_coingecko_market_data(protocol)
            coingecko_history = self._get_coingecko_history(protocol)
            
            combined_analysis = {
                "protocol": protocol,
                "timestamp": pd.Timestamp.now().isoformat(),
                
                "dune_metrics": {
                    "volume_24h_usd": dune_volume.get("volume_usd", 0),
                    "swap_count": dune_volume.get("swap_count", 0),
                    "unique_traders": dune_volume.get("unique_traders", 0),
                    "liquidity_usd": dune_liquidity.get("liquidity_usd", 0),
                    "fees_24h_usd": dune_fees.get("fee_usd", 0),
                    "transaction_count": dune_transactions.get("tx_count", 0),
                    "top_pairs": dune_liquidity.get("top_pairs", [])
                },
                
                "coingecko_metrics": {
                    "current_prices": coingecko_prices,
                    "market_cap_usd": coingecko_market.get("market_cap", 0),
                    "market_cap_rank": coingecko_market.get("market_cap_rank", 0),
                    "volume_24h_usd": coingecko_market.get("volume_24h", 0),
                    "price_change_24h_percent": coingecko_market.get("price_change_percentage_24h", 0),
                    "ath": coingecko_market.get("ath", 0),
                    "atl": coingecko_market.get("atl", 0),
                    "circulating_supply": coingecko_market.get("circulating_supply", 0)
                },
                
                "historical_data": {
                    "price_history_7d": coingecko_history.get("prices", []),
                    "volume_history_7d": coingecko_history.get("volumes", []),
                    "market_cap_history_7d": coingecko_history.get("market_caps", [])
                },
                
                "correlation_analysis": {
                    "price_vs_volume_correlation": self._calculate_correlation(
                        coingecko_history.get("prices", []),
                        coingecko_history.get("volumes", [])
                    ),
                    "on_chain_vs_market_volume_ratio": self._calculate_volume_ratio(
                        dune_volume.get("volume_usd", 0),
                        coingecko_market.get("volume_24h", 0)
                    ),
                    "liquidity_health": self._assess_liquidity_health(
                        dune_liquidity.get("liquidity_usd", 0),
                        dune_volume.get("volume_usd", 0)
                    )
                },
                
                "derived_metrics": {
                    "volume_trend_24h": self._calculate_trend(dune_volume),
                    "price_momentum_24h": coingecko_market.get("price_change_percentage_24h", 0),
                    "liquidity_to_volume_ratio": self._calculate_liquidity_ratio(
                        dune_liquidity.get("liquidity_usd", 0),
                        dune_volume.get("volume_usd", 1)
                    ),
                    "fee_generation_rate": self._calculate_fee_rate(
                        dune_fees.get("fee_usd", 0),
                        dune_volume.get("volume_usd", 1)
                    ),
                    "market_dominance": coingecko_market.get("market_cap_rank", 999)
                }
            }
            
            print(f"[Query Agent] [OK] Analise concluida para {protocol}")
            tracker.print_summary()
            return combined_analysis
        
        except Exception as e:
            print(f"[Query Agent] [ERRO] Erro: {str(e)}")
            tracker.print_summary()
            return self._get_empty_analysis(protocol)
    
    def _get_dune_volume(self, protocol: str) -> Dict:
        """Extrai volume on-chain da Dune"""
        return self.dune.get_volume_by_protocol(protocol, hours=24)
    
    def _get_dune_liquidity(self, protocol: str) -> Dict:
        """Extrai liquidez dos pools da Dune"""
        return self.dune.get_liquidity_pools(protocol)
    
    def _get_dune_fees(self, protocol: str) -> Dict:
        """Extrai fees gerados da Dune"""
        return self.dune.get_protocol_fees(protocol, days=1)
    
    def _get_dune_transactions(self, protocol: str) -> Dict:
        """Extrai dados de transações da Dune"""
        return self.dune.get_transactions(protocol)
    
    def _get_coingecko_prices(self, protocol: str) -> Dict:
        """Extrai preços da CoinGecko"""
        token_map = {
            "uniswap": ["ethereum", "uniswap"],
            "aave": ["ethereum", "aave"],
            "curve": ["ethereum", "curve-dao-token"],
            "lido": ["ethereum", "lido"],
        }
        tokens = token_map.get(protocol, ["ethereum"])
        
        prices = {}
        for token in tokens:
            price_data = self.coingecko.get_token_price(token)
            if token in price_data:
                prices[token] = price_data[token].get("usd", 0)
        
        return prices
    
    def _get_coingecko_market_data(self, protocol: str) -> Dict:
        """Extrai dados de mercado da CoinGecko"""
        token_id = self._get_token_id(protocol)
        market_data = self.coingecko.get_token_market_data(token_id)
        
        if 'market_data' in market_data:
            mc = market_data.get('market_data', {})
            return {
                "market_cap": mc.get('market_cap', {}).get('usd', 0),
                "market_cap_rank": market_data.get('market_cap_rank', 0),
                "volume_24h": mc.get('total_volume', {}).get('usd', 0),
                "price_change_percentage_24h": mc.get('price_change_percentage_24h', 0),
                "ath": mc.get('ath', {}).get('usd', 0),
                "atl": mc.get('atl', {}).get('usd', 0),
                "circulating_supply": market_data.get('market_data', {}).get('circulating_supply', 0)
            }
        return {}
    
    def _get_coingecko_history(self, protocol: str) -> Dict:
        """Extrai histórico de preços e volumes da CoinGecko"""
        token_id = self._get_token_id(protocol)
        return self.coingecko.get_market_chart_data(token_id, days=7)
    
    def _get_token_id(self, protocol: str) -> str:
        """Mapeia protocolo para token ID da CoinGecko"""
        token_map = {
            "uniswap": "uniswap",
            "aave": "aave",
            "curve": "curve-dao-token",
            "lido": "lido",
            "ethereum": "ethereum"
        }
        return token_map.get(protocol, "ethereum")
    
    def _calculate_correlation(self, prices: list, volumes: list) -> float:
        """Calcula correlação entre preço e volume"""
        if len(prices) < 2 or len(volumes) < 2:
            return 0.0
        
        try:
            price_values = [p[1] for p in prices]
            volume_values = [v[1] for v in volumes]
            correlation = np.corrcoef(price_values, volume_values)[0, 1]
            return float(correlation) if not np.isnan(correlation) else 0.0
        except:
            return 0.0
    
    def _calculate_volume_ratio(self, on_chain_vol: float, market_vol: float) -> float:
        """Calcula razão entre volume on-chain e volume de mercado"""
        if market_vol == 0:
            return 0.0
        return round((on_chain_vol / market_vol) * 100, 2)
    
    def _assess_liquidity_health(self, liquidity: float, volume: float) -> str:
        """Avalia saúde da liquidez"""
        if volume == 0:
            return "Unknown"
        
        ratio = liquidity / volume
        if ratio > 0.5:
            return "Excellent"
        elif ratio > 0.2:
            return "Good"
        elif ratio > 0.05:
            return "Fair"
        else:
            return "Poor"
    
    def _calculate_trend(self, volume_data: Dict) -> str:
        """Calcula tendência de volume"""
        current = volume_data.get("volume_usd", 0)
        previous = volume_data.get("previous_volume_usd", 0)
        
        if previous == 0:
            return "Neutral"
        
        change = ((current - previous) / previous) * 100
        if change > 10:
            return "Strong Uptrend"
        elif change > 0:
            return "Uptrend"
        elif change > -10:
            return "Downtrend"
        else:
            return "Strong Downtrend"
    
    def _calculate_liquidity_ratio(self, liquidity: float, volume: float) -> float:
        """Calcula razão liquidez/volume"""
        if volume == 0:
            return 0.0
        return round(liquidity / volume, 2)
    
    def _calculate_fee_rate(self, fees: float, volume: float) -> float:
        """Calcula taxa de geração de fees em basis points"""
        if volume == 0:
            return 0.0
        return round((fees / volume) * 10000, 2)
    
    def _get_empty_analysis(self, protocol: str) -> Dict[str, Any]:
        """Retorna estrutura vazia em caso de erro"""
        return {
            "protocol": protocol,
            "timestamp": pd.Timestamp.now().isoformat(),
            "dune_metrics": {},
            "coingecko_metrics": {},
            "historical_data": {},
            "correlation_analysis": {},
            "derived_metrics": {},
            "error": "Failed to fetch data"
        }
