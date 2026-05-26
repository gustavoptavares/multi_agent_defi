"""
LLM Client - Wrapper para OpenAI GPT-4
Configurado APENAS para OpenAI (sem suporte a outros providers)
"""

from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """
    Cliente LLM para OpenAI GPT-4
    Suporta fallback gracioso se LLM nao estiver disponivel
    """
    
    def __init__(self, timeout: int = 30):
        """
        Inicializa cliente OpenAI
        
        Args:
            timeout: tempo maximo de espera em segundos
        """
        self.provider = "openai"
        self.timeout = timeout
        self.model = None
        self.client = None
        self.available = False
        
        self._initialize_client()
    
    def _initialize_client(self):
        """Inicializa o cliente OpenAI"""
        try:
            from openai import OpenAI
            
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("[LLM] [WARN] OPENAI_API_KEY nao configurada")
                self.available = False
                return
            
            self.client = OpenAI(api_key=api_key)
            self.model = "gpt-4o"
            self.available = True
            print("[LLM] [OK] Cliente OpenAI (GPT-4o) inicializado com sucesso")
        
        except ImportError as e:
            print(f"[LLM] [ERROR] Erro ao importar openai: {str(e)}")
            print("[LLM] [INFO] Instale com: pip install openai")
            self.available = False
        except Exception as e:
            print(f"[LLM] [ERROR] Erro ao inicializar OpenAI: {str(e)}")
            self.available = False
    
    def generate(self, prompt: str, max_tokens: int = 1024) -> Optional[str]:
        """
        Gera resposta usando OpenAI GPT-4o
        
        Args:
            prompt: Prompt para o modelo
            max_tokens: Numero maximo de tokens na resposta
        
        Returns:
            Texto gerado ou None se erro/nao disponivel
        """
        if not self.available or not self.client:
            print("[LLM] [WARN] LLM nao disponivel, retornando None")
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"[LLM] [ERROR] Erro ao gerar resposta: {str(e)}")
            return None
    
    def is_available(self) -> bool:
        """Retorna se LLM esta disponivel"""
        return self.available
    
    def __repr__(self) -> str:
        status = "[OK] Disponivel" if self.available else "[ERROR] Indisponivel"
        return f"LLMClient({self.provider}, {self.model}) - {status}"
