import pandas as pd
from typing import Dict, Any, List
from tools.sql_tool import SQLTool
from datetime import datetime

class ETLPipeline:
    """
    Pipeline ETL para extrair, transformar e carregar dados no DuckDB
    """
    
    def __init__(self):
        self.sql = SQLTool()
        self._initialize_tables()
    
    def _initialize_tables(self):
        """Inicializa tabelas no DuckDB"""
        
        schema_volume = {
            "protocol": "VARCHAR",
            "volume_usd": "DOUBLE",
            "swap_count": "INTEGER",
            "unique_traders": "INTEGER",
            "timestamp": "TIMESTAMP",
            "fetched_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        }
        self.sql.create_table("dune_volume_24h", schema_volume)
        
        schema_prices = {
            "token_id": "VARCHAR",
            "token_symbol": "VARCHAR",
            "current_price": "DOUBLE",
            "market_cap": "DOUBLE",
            "volume_24h": "DOUBLE",
            "price_change_24h": "DOUBLE",
            "timestamp": "TIMESTAMP",
            "fetched_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        }
        self.sql.create_table("coingecko_prices", schema_prices)
        
        schema_anomalies = {
            "anomaly_type": "VARCHAR",
            "severity": "INTEGER",
            "protocol": "VARCHAR",
            "description": "VARCHAR",
            "detected_at": "TIMESTAMP",
            "fetched_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        }
        self.sql.create_table("anomalies", schema_anomalies)
        
        schema_reports = {
            "protocol": "VARCHAR",
            "report_text": "VARCHAR",
            "risk_score": "DOUBLE",
            "generated_at": "TIMESTAMP",
            "fetched_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        }
        self.sql.create_table("reports", schema_reports)
    
    def load_volume_data(self, protocol: str, dune_data: Dict[str, Any]):
        """Carrega dados de volume no DuckDB"""
        try:
            df = pd.DataFrame([{
                "protocol": protocol,
                "volume_usd": dune_data.get("volume_usd", 0),
                "swap_count": dune_data.get("swap_count", 0),
                "unique_traders": dune_data.get("unique_traders", 0),
                "timestamp": datetime.now()
            }])
            
            self.sql.insert_data("dune_volume_24h", df)
            print(f"✅ Volume data loaded for {protocol}")
            return True
        except Exception as e:
            print(f"❌ Error loading volume data: {e}")
            return False
    
    def load_price_data(self, token_id: str, coingecko_data: Dict[str, Any]):
        """Carrega dados de preço no DuckDB"""
        try:
            df = pd.DataFrame([{
                "token_id": token_id,
                "token_symbol": coingecko_data.get("symbol", ""),
                "current_price": coingecko_data.get("usd", 0),
                "market_cap": coingecko_data.get("usd_market_cap", 0),
                "volume_24h": coingecko_data.get("usd_24h_vol", 0),
                "price_change_24h": coingecko_data.get("usd_24h_change", 0),
                "timestamp": datetime.now()
            }])
            
            self.sql.insert_data("coingecko_prices", df)
            print(f"✅ Price data loaded for {token_id}")
            return True
        except Exception as e:
            print(f"❌ Error loading price data: {e}")
            return False
    
    def load_anomalies(self, anomalies: List[Dict]):
        """Carrega anomalias detectadas no DuckDB"""
        try:
            data = []
            for anomaly in anomalies:
                data.append({
                    "anomaly_type": anomaly.get("anomaly_type", ""),
                    "severity": anomaly.get("severity", 0),
                    "protocol": anomaly.get("protocol", ""),
                    "description": anomaly.get("description", ""),
                    "detected_at": datetime.fromisoformat(anomaly.get("timestamp", datetime.now().isoformat()))
                })
            
            if data:
                df = pd.DataFrame(data)
                self.sql.insert_data("anomalies", df)
                print(f"✅ {len(anomalies)} anomalies loaded")
            return True
        except Exception as e:
            print(f"❌ Error loading anomalies: {e}")
            return False
    
    def load_report(self, protocol: str, report_text: str, risk_score: float):
        """Carrega relatório no DuckDB"""
        try:
            df = pd.DataFrame([{
                "protocol": protocol,
                "report_text": report_text[:1000],
                "risk_score": risk_score,
                "generated_at": datetime.now()
            }])
            
            self.sql.insert_data("reports", df)
            print(f"✅ Report loaded for {protocol}")
            return True
        except Exception as e:
            print(f"❌ Error loading report: {e}")
            return False
    
    def get_volume_history(self, protocol: str, days: int = 30) -> pd.DataFrame:
        """Obtém histórico de volume"""
        return self.sql.get_volume_history(protocol, days)
    
    def get_price_history(self, token_id: str, days: int = 30) -> pd.DataFrame:
        """Obtém histórico de preços"""
        return self.sql.get_price_history(token_id, days)
    
    def get_recent_anomalies(self, protocol: str = None, limit: int = 10) -> pd.DataFrame:
        """Obtém anomalias recentes"""
        return self.sql.get_anomalies(protocol, limit)
    
    def cleanup_old_data(self, days: int = 90):
        """Remove dados antigos do banco"""
        try:
            self.sql.execute_query(f"""
                DELETE FROM dune_volume_24h 
                WHERE timestamp < NOW() - INTERVAL {days} DAY
            """)
            
            self.sql.execute_query(f"""
                DELETE FROM coingecko_prices 
                WHERE timestamp < NOW() - INTERVAL {days} DAY
            """)
            
            self.sql.execute_query(f"""
                DELETE FROM anomalies 
                WHERE detected_at < NOW() - INTERVAL {days} DAY
            """)
            
            print(f"✅ Cleaned up data older than {days} days")
            return True
        except Exception as e:
            print(f"❌ Error cleaning up data: {e}")
            return False
