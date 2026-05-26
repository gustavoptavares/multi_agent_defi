import os
import json
import pickle
from datetime import datetime, timedelta
from typing import Any, Optional, Dict
import hashlib

class CacheManager:
    """
    Gerenciador de cache para armazenar dados de APIs
    Suporta cache em memória e em disco
    """
    
    def __init__(self, cache_dir: str = "storage/parquet/"):
        self.cache_dir = cache_dir
        self.memory_cache: Dict[str, Any] = {}
        os.makedirs(cache_dir, exist_ok=True)
    
    def _get_cache_key(self, key: str) -> str:
        """Gera chave de cache com hash"""
        return hashlib.md5(key.encode()).hexdigest()
    
    def _get_cache_file(self, key: str) -> str:
        """Obtém caminho do arquivo de cache"""
        cache_key = self._get_cache_key(key)
        return os.path.join(self.cache_dir, f"{cache_key}.pkl")
    
    def set(self, key: str, value: Any, ttl_minutes: int = 60):
        """
        Armazena valor em cache
        
        Args:
            key: Chave do cache
            value: Valor a armazenar
            ttl_minutes: Tempo de vida em minutos
        """
        cache_data = {
            "value": value,
            "timestamp": datetime.now(),
            "ttl": ttl_minutes
        }
        
        self.memory_cache[key] = cache_data
        
        cache_file = self._get_cache_file(key)
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(cache_data, f)
        except Exception as e:
            print(f"Erro ao salvar cache em disco: {e}")
    
    def get(self, key: str) -> Optional[Any]:
        """
        Obtém valor do cache se ainda válido
        
        Args:
            key: Chave do cache
        
        Returns:
            Valor armazenado ou None se expirado
        """
        if key in self.memory_cache:
            cache_data = self.memory_cache[key]
            if self._is_valid(cache_data):
                return cache_data["value"]
            else:
                del self.memory_cache[key]
        
        cache_file = self._get_cache_file(key)
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    cache_data = pickle.load(f)
                
                if self._is_valid(cache_data):
                    self.memory_cache[key] = cache_data
                    return cache_data["value"]
                else:
                    os.remove(cache_file)
            except Exception as e:
                print(f"Erro ao ler cache: {e}")
        
        return None
    
    def _is_valid(self, cache_data: Dict) -> bool:
        """Verifica se cache é válido"""
        timestamp = cache_data.get("timestamp")
        ttl = cache_data.get("ttl", 60)
        
        if timestamp is None:
            return False
        
        expiry = timestamp + timedelta(minutes=ttl)
        return datetime.now() < expiry
    
    def clear(self, key: str = None):
        """
        Limpa cache
        
        Args:
            key: Se fornecido, limpa apenas essa chave. Caso contrário, limpa tudo
        """
        if key:
            if key in self.memory_cache:
                del self.memory_cache[key]
            
            cache_file = self._get_cache_file(key)
            if os.path.exists(cache_file):
                os.remove(cache_file)
        else:
            self.memory_cache.clear()
            for file in os.listdir(self.cache_dir):
                if file.endswith('.pkl'):
                    os.remove(os.path.join(self.cache_dir, file))
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Retorna informações sobre o cache"""
        cache_files = len([f for f in os.listdir(self.cache_dir) if f.endswith('.pkl')])
        
        return {
            "memory_cache_size": len(self.memory_cache),
            "disk_cache_files": cache_files,
            "cache_dir": self.cache_dir
        }

class APICache:
    """Cache específico para respostas de API"""
    
    def __init__(self):
        self.cache = CacheManager()
    
    def get_dune_cache_key(self, query_id: int, params: dict = None) -> str:
        """Gera chave para query Dune"""
        params_str = json.dumps(params or {}, sort_keys=True)
        return f"dune_{query_id}_{params_str}"
    
    def get_coingecko_cache_key(self, endpoint: str, token_id: str, days: int = 7) -> str:
        """Gera chave para CoinGecko"""
        return f"coingecko_{endpoint}_{token_id}_{days}"
    
    def cache_dune_result(self, query_id: int, params: dict, result: Any, ttl_minutes: int = 60):
        """Cache resultado da Dune"""
        key = self.get_dune_cache_key(query_id, params)
        self.cache.set(key, result, ttl_minutes)
    
    def get_dune_result(self, query_id: int, params: dict = None) -> Optional[Any]:
        """Obtém resultado da Dune do cache"""
        key = self.get_dune_cache_key(query_id, params)
        return self.cache.get(key)
    
    def cache_coingecko_result(self, endpoint: str, token_id: str, result: Any, days: int = 7, ttl_minutes: int = 60):
        """Cache resultado do CoinGecko"""
        key = self.get_coingecko_cache_key(endpoint, token_id, days)
        self.cache.set(key, result, ttl_minutes)
    
    def get_coingecko_result(self, endpoint: str, token_id: str, days: int = 7) -> Optional[Any]:
        """Obtém resultado do CoinGecko do cache"""
        key = self.get_coingecko_cache_key(endpoint, token_id, days)
        return self.cache.get(key)
