import requests
from typing import Dict, List, Optional
import pandas as pd
from utils.data_source_tracker import get_tracker

class CoinGeckoTool:
    """
    Integração com CoinGecko API para dados de mercado de criptos
    - Preços em tempo real
    - Dados históricos
    - Market cap, volume, dominância
    - Dados por cadeia (blockchain)
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        api_key: opcional (CoinGecko Free = sem key, Pro = com key)
        """
        self.base_url = "https://api.coingecko.com/api/v3"
        self.api_key = api_key
        self.timeout = 10
    
    def get_token_price(self, token_id: str, vs_currencies: str = "usd") -> Dict:
        """
        Obter preço atual de um token
        
        Args:
            token_id: ex "ethereum", "uniswap", "aave"
            vs_currencies: ex "usd", "eur", "gbp" ou lista
        
        Returns:
            {
                "ethereum": {
                    "usd": 2450.50,
                    "usd_market_cap": 294000000000,
                    "usd_24h_vol": 15000000000,
                    "usd_24h_change": 2.5
                }
            }
        """
        endpoint = f"{self.base_url}/simple/price"
        params = {
            "ids": token_id,
            "vs_currencies": vs_currencies,
            "include_market_cap": True,
            "include_24hr_vol": True,
            "include_24hr_change": True,
            "include_last_updated_at": True
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            if data:
                tracker = get_tracker()
                tracker.log_data_source(f"CoinGecko Price - {token_id.upper()}", True, "Dados da API CoinGecko")
            return data
        except requests.exceptions.RequestException as e:
            tracker = get_tracker()
            tracker.log_data_source(f"CoinGecko Price - {token_id.upper()}", False, f"API falhou: {str(e)[:30]}")
            return {}
    
    def get_token_market_data(self, token_id: str) -> Dict:
        """
        Obter dados detalhados de mercado de um token
        """
        endpoint = f"{self.base_url}/coins/{token_id}"
        params = {
            "localization": False,
            "tickers": False,
            "market_data": True,
            "community_data": False,
            "developer_data": False
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {}
    
    def get_token_history(self, token_id: str, days: int = 30) -> List[List]:
        """
        Obter dados históricos de preço (OHLCV)
        
        Args:
            token_id: ex "ethereum"
            days: 1, 7, 30, 90, 365 ou número customizado
        
        Returns:
            [[timestamp, open, high, low, close, volume], ...]
        """
        endpoint = f"{self.base_url}/coins/{token_id}/ohlc"
        params = {
            "vs_currency": "usd",
            "days": days
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return []
    
    def get_market_chart_data(self, token_id: str, days: int = 7) -> Dict:
        """
        Obter dados para gráficos (preço, volume, market cap)
        
        Returns:
            {
                "prices": [[timestamp, price], ...],
                "market_caps": [[timestamp, market_cap], ...],
                "volumes": [[timestamp, volume], ...]
            }
        """
        endpoint = f"{self.base_url}/coins/{token_id}/market_chart"
        params = {
            "vs_currency": "usd",
            "days": days,
            "interval": "daily"
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            if data and data.get("prices"):
                tracker = get_tracker()
                tracker.log_data_source(f"CoinGecko Market Chart - {token_id.upper()}", True, f"Histórico de {days} dias")
            return data
        except requests.exceptions.RequestException as e:
            tracker = get_tracker()
            tracker.log_data_source(f"CoinGecko Market Chart - {token_id.upper()}", False, f"API falhou: {str(e)[:30]}")
            return {"prices": [], "volumes": [], "market_caps": []}
    
    def get_top_gainers_losers(self, order: str = "gainers", days: int = 24) -> List[Dict]:
        """
        Obter top 10 moedas com maior ganho/queda
        
        Args:
            order: "gainers" ou "losers"
            days: 1, 7, 30
        
        Returns:
            Lista de top 10 moedas
        """
        endpoint = f"{self.base_url}/coins/markets"
        direction = "desc" if order == "gainers" else "asc"
        params = {
            "vs_currency": "usd",
            "order": f"price_change_percentage_{days}h_{direction}",
            "per_page": 10,
            "page": 1,
            "sparkline": False
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return []
    
    def get_defi_protocols(self) -> Dict:
        """
        Obter dados agregados do mercado DeFi
        
        Returns:
            {
                "defi_market_cap_usd": 50000000000,
                "defi_24h_percentage_change": 2.5,
                "eth_dominance_in_defi": 65.5,
                "tvl_usd": 45000000000,
                "top_protocols": [...]
            }
        """
        endpoint = f"{self.base_url}/global/decentralized_finance_defi"
        
        try:
            response = requests.get(endpoint, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {}
    
    def get_token_by_blockchain(self, blockchain: str = "ethereum") -> List[Dict]:
        """
        Obter tokens por blockchain
        
        Args:
            blockchain: "ethereum", "solana", "base", "arbitrum", etc
        
        Returns:
            Lista de tokens da blockchain com dados de preço
        """
        endpoint = f"{self.base_url}/coins/markets"
        params = {
            "vs_currency": "usd",
            "category": blockchain,
            "order": "market_cap_desc",
            "per_page": 50,
            "page": 1
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return []
    
    def convert_to_dataframe(self, price_data: List[List]) -> pd.DataFrame:
        """
        Converter dados de preço em DataFrame para análise
        
        Args:
            price_data: [[timestamp, price], ...]
        
        Returns:
            DataFrame com colunas [timestamp, price]
        """
        if not price_data:
            return pd.DataFrame(columns=['timestamp', 'price'])
        
        df = pd.DataFrame(price_data, columns=['timestamp', 'price'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df['price'] = df['price'].astype(float)
        return df
