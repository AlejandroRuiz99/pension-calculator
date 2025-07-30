"""
Gestor centralizado de configuración para el sistema de pensiones
Carga y gestiona todos los archivos de configuración modulares
"""

import yaml
import os
from typing import Dict, Any
from pathlib import Path


class ConfigManager:
    """Gestor centralizado de configuración del sistema de pensiones"""
    
    def __init__(self, config_dir: str = None):
        """
        Inicializar el gestor de configuración
        
        Args:
            config_dir: Directorio de configuración. Si es None, usa el directorio actual
        """
        if config_dir is None:
            self.config_dir = Path(__file__).parent
        else:
            self.config_dir = Path(config_dir)
        
        self._config = {}
        self._load_all_configs()
    
    def _load_all_configs(self):
        """Cargar todos los archivos de configuración"""
        config_files = {
            'edades': 'edades_jubilacion.yaml',
            'cotizacion': 'cotizacion_requisitos.yaml',
            'porcentajes': 'porcentajes_pension.yaml',
            'coeficientes': 'coeficientes_reductores.yaml',
            'topes': 'topes_pensiones.yaml'
        }
        
        for key, filename in config_files.items():
            file_path = self.config_dir / filename
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as file:
                    self._config[key] = yaml.safe_load(file)
            else:
                raise FileNotFoundError(f"Archivo de configuración no encontrado: {file_path}")
    
    def get_edades_jubilacion(self) -> Dict[str, Any]:
        """Obtener configuración de edades de jubilación"""
        return self._config.get('edades', {})
    
    def get_requisitos_cotizacion(self) -> Dict[str, Any]:
        """Obtener configuración de requisitos de cotización"""
        return self._config.get('cotizacion', {})
    
    def get_porcentajes_pension(self) -> Dict[str, Any]:
        """Obtener configuración de porcentajes de pensión"""
        return self._config.get('porcentajes', {})
    
    def get_coeficientes_reductores(self) -> Dict[str, Any]:
        """Obtener configuración de coeficientes reductores"""
        return self._config.get('coeficientes', {})
    
    def get_topes_pensiones(self) -> Dict[str, Any]:
        """Obtener configuración de topes de pensiones"""
        return self._config.get('topes', {})
    
    def get_edad_ordinaria(self, año: int, años_cotizados: float) -> float:
        """
        Obtener edad ordinaria según año y años cotizados
        
        Args:
            año: Año de jubilación
            años_cotizados: Años cotizados del trabajador
            
        Returns:
            Edad ordinaria aplicable
        """
        edades_config = self.get_edades_jubilacion()
        
        if año >= 2027:
            config_año = edades_config['edades_por_año']['2027_en_adelante']
        else:
            config_año = edades_config['edades_por_año'].get(
                año, 
                edades_config['edades_por_año'][2025]
            )
        
        if años_cotizados >= config_año['cotizacion_para_reduccion']:
            return config_año['edad_ordinaria_reducida']
        else:
            # Convertir a años decimales para el período transitorio
            edad_base = config_año['edad_ordinaria_max']
            if año == 2025:
                return edad_base + (8/12)  # 66 años y 8 meses
            elif año == 2026:
                return edad_base + (10/12)  # 66 años y 10 meses
            elif año == 2024:
                return edad_base + (6/12)  # 66 años y 6 meses
            else:
                return edad_base
    
    def get_carencia_minima(self, tipo_jubilacion: str) -> int:
        """
        Obtener carencia mínima según tipo de jubilación
        
        Args:
            tipo_jubilacion: Tipo de jubilación
            
        Returns:
            Años de carencia mínima requeridos
        """
        cotizacion_config = self.get_requisitos_cotizacion()
        return cotizacion_config['por_tipo'].get(tipo_jubilacion, 15)
    
    def get_limite_anticipacion(self, tipo_jubilacion: str) -> int:
        """
        Obtener límite de anticipación en meses
        
        Args:
            tipo_jubilacion: Tipo de jubilación anticipada
            
        Returns:
            Meses máximos de anticipación
        """
        edades_config = self.get_edades_jubilacion()
        limites = edades_config.get('limites_anticipacion', {})
        
        if tipo_jubilacion == "anticipada_involuntaria":
            return limites.get('involuntaria', 48)
        elif tipo_jubilacion == "anticipada_voluntaria":
            return limites.get('voluntaria', 24)
        elif tipo_jubilacion == "parcial":
            return limites.get('parcial_con_relevo', 36)
        
        return 0
    
    def get_coeficiente_reductor_config(self, tipo_anticipacion: str, años_cotizados: float) -> Dict[str, float]:
        """
        Obtener configuración de coeficientes reductores
        
        Args:
            tipo_anticipacion: 'involuntaria' o 'voluntaria'
            años_cotizados: Años cotizados del trabajador
            
        Returns:
            Diccionario con coeficientes por meses
        """
        coef_config = self.get_coeficientes_reductores()
        
        # Determinar tramo de años cotizados
        if años_cotizados < 38.5:
            tramo = 'menos_38_5_años'
        elif años_cotizados < 41.5:
            tramo = 'entre_38_5_y_41_5_años'
        elif años_cotizados < 44.5:
            tramo = 'entre_41_5_y_44_5_años'
        else:
            tramo = 'mas_44_5_años'
        
        return coef_config[tipo_anticipacion][tramo]
    
    def get_pension_maxima_anual(self) -> float:
        """Obtener pensión máxima anual"""
        topes_config = self.get_topes_pensiones()
        return topes_config['pension_maxima']['anual']
    
    def get_pension_minima(self, edad: float) -> float:
        """
        Obtener pensión mínima según edad (aplicando valor estándar)
        
        Args:
            edad: Edad del pensionista
            
        Returns:
            Pensión mínima anual
        """
        topes_config = self.get_topes_pensiones()
        minimas = topes_config['pensiones_minimas']
        
        # Usar valor estándar sin cónyuge
        sufijo = "_65_mas" if edad >= 65 else "_menos_65"
        key = f"sin_conyuge{sufijo}"
        
        return minimas.get(key, minimas['sin_conyuge_65_mas'])
    
    def get_limite_ingresos_complemento(self) -> float:
        """
        Obtener límite de ingresos para complemento a mínimos
        
        Returns:
            Límite de ingresos anuales
        """
        topes_config = self.get_topes_pensiones()
        limites = topes_config['limites_ingresos_complemento']
        
        return limites['general']
    
    def get_config(self) -> Dict[str, Any]:
        """
        Obtener toda la configuración del sistema
        
        Returns:
            Diccionario con toda la configuración
        """
        return {
            'edades_jubilacion': self.get_edades_jubilacion(),
            'cotizacion_minima': self.get_requisitos_cotizacion(),
            'porcentajes_pension': self.get_porcentajes_pension(),
            'coeficientes_reductores': self.get_coeficientes_reductores(),
            'topes_pension_2025': self.get_topes_pensiones()
        }
    
    def reload_config(self):
        """Recargar toda la configuración desde los archivos"""
        self._config.clear()
        self._load_all_configs()


# Instancia global del gestor de configuración
config_manager = ConfigManager() 