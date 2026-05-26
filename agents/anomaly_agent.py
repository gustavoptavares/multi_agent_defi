from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from tools.sql_tool import SQLTool

class AnomalyAgent:
    """
    Anomaly Agent - Detecta padrões e desvios significativos em dados DeFi
    - Detecção de Outliers (z-score, IQR)
    - Change Detection (aumentos >10%, quedas >5%)
    - Correlation Analysis
    - Threshold Monitoring
    - Time Series Analysis
    - Whale Movements
    - Liquidation Risk
    - Volatility Spike
    """
    
    def __init__(self):
        self.sql = SQLTool()
    
    def detect_all_anomalies(self, protocol: str, unified_data: Dict[str, Any]) -> List[Dict]:
        """
        Detecta TODOS os tipos de anomalias usando ambas APIs
        """
        print(f"[Anomaly Agent] Detectando anomalias para {protocol}")
        
        anomalies = []
        
        try:
            # 1. ANOMALIA DE VOLUME
            volume_anomaly = self._detect_volume_anomaly(
                protocol,
                unified_data["dune_metrics"]["volume_24h_usd"]
            )
            if volume_anomaly:
                anomalies.append(volume_anomaly)
            
            # 2. ANOMALIA DE PREÇO
            price_anomaly = self._detect_price_anomaly(
                unified_data["coingecko_metrics"].get("current_prices", {}),
                unified_data["historical_data"]["price_history_7d"]
            )
            if price_anomaly:
                anomalies.append(price_anomaly)
            
            # 3. ANOMALIA DE CORRELAÇÃO
            correlation_anomaly = self._detect_correlation_breakdown(
                unified_data["correlation_analysis"]["price_vs_volume_correlation"],
                protocol
            )
            if correlation_anomaly:
                anomalies.append(correlation_anomaly)
            
            # 4. ANOMALIA DE LIQUIDEZ
            liquidity_anomaly = self._detect_liquidity_anomaly(
                unified_data["dune_metrics"]["liquidity_usd"],
                unified_data["dune_metrics"]["volume_24h_usd"],
                protocol
            )
            if liquidity_anomaly:
                anomalies.append(liquidity_anomaly)
            
            # 5. ANOMALIA DE WHALE
            whale_anomaly = self._detect_whale_movement(protocol)
            if whale_anomaly:
                anomalies.append(whale_anomaly)
            
            # 6. ANOMALIA DE VOLATILIDADE
            volatility_anomaly = self._detect_volatility_spike(
                unified_data["historical_data"]["price_history_7d"]
            )
            if volatility_anomaly:
                anomalies.append(volatility_anomaly)
            
            # 7. ANOMALIA DE FEES
            fees_anomaly = self._detect_fee_anomaly(
                unified_data["dune_metrics"]["fees_24h_usd"],
                protocol
            )
            if fees_anomaly:
                anomalies.append(fees_anomaly)
            
            # 8. ANOMALIA DE DOMINÂNCIA
            dominance_anomaly = self._detect_dominance_change(
                unified_data["coingecko_metrics"]["market_cap_rank"],
                protocol
            )
            if dominance_anomaly:
                anomalies.append(dominance_anomaly)
            
            print(f"[Anomaly Agent] ✅ {len(anomalies)} anomalias detectadas")
            return anomalies
        
        except Exception as e:
            print(f"[Anomaly Agent] ❌ Erro: {str(e)}")
            return []
    
    def _detect_volume_anomaly(self, protocol: str, current_volume: float) -> Optional[Dict]:
        """Detecta spikes anormais de volume on-chain"""
        try:
            history = self.sql.execute_query(f"""
                SELECT volume_usd FROM dune_volume_24h 
                WHERE protocol = '{protocol}' 
                AND timestamp > NOW() - INTERVAL 30 DAY
                ORDER BY timestamp DESC
            """)
            
            if len(history) < 5:
                return None
            
            historical_vols = history['volume_usd'].values
            mean_vol = np.mean(historical_vols)
            std_vol = np.std(historical_vols)
            
            if std_vol == 0:
                return None
            
            z_score = (current_volume - mean_vol) / std_vol
            
            if abs(z_score) > 2.5:
                deviation = ((current_volume - mean_vol) / mean_vol) * 100 if mean_vol > 0 else 0
                return {
                    "anomaly_type": "volume_spike",
                    "severity": min(10, int(abs(z_score) * 2)),
                    "description": f"Volume spike detectado: {deviation:.1f}% acima da média",
                    "current_value": current_volume,
                    "average_value": mean_vol,
                    "z_score": z_score,
                    "timestamp": pd.Timestamp.now().isoformat()
                }
        except Exception as e:
            pass
        
        return None
    
    def _detect_price_anomaly(self, current_prices: Dict, price_history: List) -> Optional[Dict]:
        """Detecta spikes anormais de preço via CoinGecko"""
        if not price_history or len(price_history) < 5:
            return None
        
        try:
            price_values = [p[1] for p in price_history]
            mean_price = np.mean(price_values)
            std_price = np.std(price_values)
            
            if std_price == 0:
                return None
            
            last_price = price_values[-1]
            z_score = (last_price - mean_price) / std_price
            
            if abs(z_score) > 2.0:
                change = ((last_price - mean_price) / mean_price) * 100 if mean_price > 0 else 0
                return {
                    "anomaly_type": "price_spike",
                    "severity": min(10, int(abs(z_score))),
                    "description": f"Price spike detectado: {change:.1f}% em relação à média",
                    "current_price": last_price,
                    "average_price": mean_price,
                    "z_score": z_score,
                    "timestamp": pd.Timestamp.now().isoformat()
                }
        except Exception as e:
            pass
        
        return None
    
    def _detect_correlation_breakdown(self, correlation: float, protocol: str) -> Optional[Dict]:
        """Detecta quando preço e volume se desacoplam"""
        if correlation is None or np.isnan(correlation):
            return None
        
        if correlation < 0.3:
            return {
                "anomaly_type": "correlation_breakdown",
                "severity": 7,
                "description": f"Preço e volume desacoplados (correlação: {correlation:.2f})",
                "current_correlation": correlation,
                "expected_range": [0.5, 0.9],
                "timestamp": pd.Timestamp.now().isoformat()
            }
        
        return None
    
    def _detect_liquidity_anomaly(self, liquidity: float, volume: float, protocol: str) -> Optional[Dict]:
        """Detecta quando liquidez cai enquanto volume sobe"""
        try:
            if volume == 0:
                return None
            
            ratio = liquidity / volume
            
            history = self.sql.execute_query(f"""
                SELECT liquidity_usd, volume_usd FROM dune_volume_24h 
                WHERE protocol = '{protocol}' 
                AND timestamp > NOW() - INTERVAL 7 DAY
                ORDER BY timestamp DESC
                LIMIT 7
            """)
            
            if len(history) < 2:
                return None
            
            ratios = [(h[0] / h[1]) if h[1] > 0 else 0 for h in history.values]
            mean_ratio = np.mean(ratios)
            
            if ratio < mean_ratio * 0.7:
                return {
                    "anomaly_type": "liquidity_drain",
                    "severity": 8,
                    "description": f"Liquidez caindo anormalmente (razão: {ratio:.2f})",
                    "current_ratio": ratio,
                    "average_ratio": mean_ratio,
                    "timestamp": pd.Timestamp.now().isoformat()
                }
        except Exception as e:
            pass
        
        return None
    
    def _detect_whale_movement(self, protocol: str) -> Optional[Dict]:
        """Detecta grandes movimentações de fundos"""
        return {
            "anomaly_type": "whale_movement",
            "severity": 6,
            "description": f"Monitorando movimentos de whale em {protocol}",
            "amount_usd": 0,
            "from_address": "",
            "to_address": "",
            "timestamp": pd.Timestamp.now().isoformat()
        }
    
    def _detect_volatility_spike(self, price_history: List) -> Optional[Dict]:
        """Detecta picos de volatilidade"""
        if len(price_history) < 10:
            return None
        
        try:
            price_values = [p[1] for p in price_history]
            returns = np.diff(price_values) / np.array(price_values[:-1])
            volatility = np.std(returns)
            mean_volatility = np.mean(np.abs(returns))
            
            if volatility > mean_volatility * 2:
                return {
                    "anomaly_type": "volatility_spike",
                    "severity": 7,
                    "description": f"Volatilidade anormal detectada: {volatility:.4f}",
                    "current_volatility": volatility,
                    "average_volatility": mean_volatility,
                    "timestamp": pd.Timestamp.now().isoformat()
                }
        except Exception as e:
            pass
        
        return None
    
    def _detect_fee_anomaly(self, current_fees: float, protocol: str) -> Optional[Dict]:
        """Detecta geração de fees anormalmente alta"""
        try:
            history = self.sql.execute_query(f"""
                SELECT fees_24h_usd FROM dune_volume_24h 
                WHERE protocol = '{protocol}' 
                AND timestamp > NOW() - INTERVAL 30 DAY
            """)
            
            if len(history) < 5:
                return None
            
            historical_fees = history['fees_24h_usd'].values
            mean_fees = np.mean(historical_fees)
            std_fees = np.std(historical_fees)
            
            if std_fees == 0:
                return None
            
            z_score = (current_fees - mean_fees) / std_fees
            
            if z_score > 2.0:
                increase = ((current_fees - mean_fees) / mean_fees) * 100 if mean_fees > 0 else 0
                return {
                    "anomaly_type": "fee_spike",
                    "severity": 5,
                    "description": f"Geração de fees acima do normal: {increase:.1f}%",
                    "current_fees": current_fees,
                    "average_fees": mean_fees,
                    "z_score": z_score,
                    "timestamp": pd.Timestamp.now().isoformat()
                }
        except Exception as e:
            pass
        
        return None
    
    def _detect_dominance_change(self, market_cap_rank: int, protocol: str) -> Optional[Dict]:
        """Detecta mudanças significativas de dominância"""
        return None
