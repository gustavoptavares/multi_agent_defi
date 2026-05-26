import duckdb
from typing import Dict, List, Any, Optional
import pandas as pd

class SQLTool:
    """
    Ferramenta para executar queries SQL no DuckDB em-memory
    """
    
    def __init__(self, db_path: str = None):
        self.conn = None
        self._init_connection()
    
    def _init_connection(self):
        """Inicializa conexão com DuckDB em-memory"""
        try:
            self.conn = duckdb.connect(":memory:")
        except Exception as e:
            print(f"[SQLTool] Erro ao inicializar: {str(e)}")
            self.conn = None
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Executa uma query SQL e retorna DataFrame
        
        Args:
            query: Query SQL
        
        Returns:
            DataFrame com resultados
        """
        try:
            if self.conn is None:
                return pd.DataFrame()
            result = self.conn.execute(query).fetch_df()
            return result
        except Exception as e:
            return pd.DataFrame({"error": [str(e)]})
    
    def execute_raw(self, query: str) -> List[Dict]:
        """
        Executa query e retorna lista de dicts
        """
        try:
            if self.conn is None:
                return []
            result = self.conn.execute(query).fetchall()
            columns = [desc[0] for desc in self.conn.description] if self.conn.description else []
            return [dict(zip(columns, row)) for row in result]
        except Exception as e:
            return [{"error": str(e)}]
    
    def create_table(self, table_name: str, schema: Dict[str, str]) -> bool:
        """
        Cria uma tabela no DuckDB
        
        Args:
            table_name: Nome da tabela
            schema: Dicionário {coluna: tipo}
        
        Returns:
            True se bem-sucedido
        """
        try:
            if self.conn is None:
                return False
            columns_sql = ", ".join([f"{col} {dtype}" for col, dtype in schema.items()])
            query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_sql})"
            self.conn.execute(query)
            return True
        except Exception as e:
            print(f"Error creating table: {e}")
            return False
    
    def insert_data(self, table_name: str, data: pd.DataFrame) -> bool:
        """
        Insere dados em uma tabela
        
        Args:
            table_name: Nome da tabela
            data: DataFrame com dados
        
        Returns:
            True se bem-sucedido
        """
        try:
            if self.conn is None:
                return False
            self.conn.register("temp_data", data)
            self.conn.execute(f"INSERT INTO {table_name} SELECT * FROM temp_data")
            return True
        except Exception as e:
            print(f"Error inserting data: {e}")
            return False
    
    def get_volume_history(self, protocol: str, days: int = 30) -> pd.DataFrame:
        """
        Obtém histórico de volume do protocolo
        """
        query = f"""
            SELECT * FROM dune_volume_24h 
            WHERE protocol = '{protocol}' 
            AND timestamp > NOW() - INTERVAL {days} DAY
            ORDER BY timestamp DESC
        """
        return self.execute_query(query)
    
    def get_price_history(self, token_id: str, days: int = 30) -> pd.DataFrame:
        """
        Obtém histórico de preços do token
        """
        query = f"""
            SELECT * FROM coingecko_prices 
            WHERE token_id = '{token_id}' 
            AND timestamp > NOW() - INTERVAL {days} DAY
            ORDER BY timestamp DESC
        """
        return self.execute_query(query)
    
    def get_anomalies(self, protocol: str = None, limit: int = 10) -> pd.DataFrame:
        """
        Obtém anomalias detectadas
        """
        if protocol:
            query = f"""
                SELECT * FROM anomalies 
                WHERE protocol = '{protocol}'
                ORDER BY detected_at DESC
                LIMIT {limit}
            """
        else:
            query = f"""
                SELECT * FROM anomalies 
                ORDER BY detected_at DESC
                LIMIT {limit}
            """
        return self.execute_query(query)
    
    def close(self):
        """Fecha conexão com DuckDB"""
        if self.conn:
            self.conn.close()
            self.conn = None
