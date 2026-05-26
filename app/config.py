import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configurações principais da aplicação"""
    
    DUNE_API_KEY = os.getenv("DUNE_API_KEY", "")
    COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false")
    LANGCHAIN_ENDPOINT = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
    LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "defi-intelligence-system")
    
    DB_PATH = ":memory:"
    PARQUET_PATH = "storage/parquet/"
    
    SUPPORTED_PROTOCOLS = [
        "uniswap",
        "aave",
        "curve",
        "lido",
        "maker",
        "compound",
        "balancer",
        "yearn"
    ]
    
    STREAMLIT_CONFIG = {
        "page_title": "DeFi Intelligence System",
        "page_icon": "📊",
        "layout": "wide",
        "initial_sidebar_state": "expanded",
    }
    
    CHART_CONFIG = {
        "responsive": True,
        "displayModeBar": True,
        "displaylogo": False,
    }
    
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.5"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4096"))

class DevelopmentConfig(Config):
    """Configurações para desenvolvimento"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Configurações para produção"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Configurações para testes"""
    DEBUG = True
    TESTING = True
    DUNE_API_KEY = "test_key"
    COINGECKO_API_KEY = "test_key"

def get_config():
    """Obtém configuração baseada no ambiente"""
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    config_map = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig,
    }
    
    return config_map.get(env, DevelopmentConfig)()
