class DataSourceTracker:
    """
    Rastreia a origem de todos os dados (real vs simulado)
    Mantém um log centralizado do que é real e o que é fallback
    """
    
    def __init__(self):
        self.sources = {}
        self.real_data_count = 0
        self.simulated_data_count = 0
        self.log_entries = []
    
    def log_data_source(self, source_name: str, is_real: bool, details: str = ""):
        """
        Registra a origem de um dado
        
        Args:
            source_name: Nome da fonte (ex: "Dune Volume", "CoinGecko Price")
            is_real: True se dados reais, False se simulados
            details: Detalhes adicionais
        """
        source_type = "[REAL]" if is_real else "[SIMULATED]"
        
        if is_real:
            self.real_data_count += 1
        else:
            self.simulated_data_count += 1
        
        log_msg = f"{source_type} | {source_name}"
        if details:
            log_msg += f" | {details}"
        
        self.log_entries.append(log_msg)
        print(f"[DataSource] {log_msg}")
        
        return is_real
    
    def get_summary(self) -> dict:
        """Retorna sumário das fontes de dados"""
        total = self.real_data_count + self.simulated_data_count
        
        return {
            "total_sources": total,
            "real_data": self.real_data_count,
            "simulated_data": self.simulated_data_count,
            "real_percentage": round((self.real_data_count / total * 100) if total > 0 else 0, 1),
            "using_real_apis": self.simulated_data_count == 0,
            "log_entries": self.log_entries
        }
    
    def print_summary(self):
        """Imprime sumário formatado"""
        summary = self.get_summary()
        
        print("\n" + "="*80)
        print("SUMARIO DE FONTES DE DADOS")
        print("="*80)
        print(f"Total de fontes: {summary['total_sources']}")
        print(f"Dados Reais: {summary['real_data']}")
        print(f"Dados Simulados: {summary['simulated_data']}")
        print(f"Percentual de dados reais: {summary['real_percentage']}%")
        print(f"Status: {'[OK] Usando APIs reais' if summary['using_real_apis'] else '[AVISO] Usando dados simulados como fallback'}")
        print("="*80 + "\n")
    
    def reset(self):
        """Reseta o rastreador"""
        self.sources = {}
        self.real_data_count = 0
        self.simulated_data_count = 0
        self.log_entries = []


global_tracker = DataSourceTracker()

def get_tracker():
    return global_tracker
