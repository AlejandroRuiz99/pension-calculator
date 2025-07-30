"""
Validaciones específicas para Jubilación Demorada
Contiene las reglas de validación específicas del tipo 'demorada'
"""

from typing import List
from models.pension_models import SolicitudPension, ErrorValidacion
from config.config_manager import ConfigManager


class ValidationDemorada:
    """Validaciones específicas para jubilación demorada"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self.reglas_aplicadas: List[str] = []
        self.observaciones: List[str] = []
    
    def validar(self, solicitud: SolicitudPension) -> List[ErrorValidacion]:
        """Validar requisitos específicos de jubilación demorada"""
        errores = []
        
        if not solicitud.datos_demorada:
            errores.append(ErrorValidacion(
                codigo="E050",
                mensaje="Faltan datos específicos de jubilación demorada",
                regla_aplicada="R050"
            ))
            return errores
        
        edad_jubilacion = self._calcular_edad_jubilacion(
            solicitud.fecha_nacimiento, 
            solicitud.fecha_jubilacion_deseada
        )
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        
        # R050: Edad superior a ordinaria
        config_edades = self.config.get_edades_jubilacion()
        ano_jubilacion = solicitud.fecha_jubilacion_deseada.year
        edad_ordinaria = self._obtener_edad_ordinaria(ano_jubilacion, anos_cotizados, config_edades)
        
        if edad_jubilacion <= edad_ordinaria:
            errores.append(ErrorValidacion(
                codigo="E050",
                mensaje=f"Edad insuficiente para jubilación demorada: {edad_jubilacion:.1f} años (debe ser > {edad_ordinaria:.1f} años)",
                regla_aplicada="R050"
            ))
        else:
            self.reglas_aplicadas.append(f"R050: Edad válida para demorada ({edad_jubilacion:.1f} años > {edad_ordinaria:.1f} años)")
        
        return errores
    
    def _obtener_edad_ordinaria(self, ano_jubilacion: int, anos_cotizados: float, config_edades: dict) -> float:
        """Obtener la edad ordinaria de jubilación según año y cotización"""
        
        if ano_jubilacion >= 2027:
            # A partir de 2027: 67 años o 65 con 38.5 años cotizados
            if anos_cotizados >= 38.5:
                return 65.0
            else:
                return 67.0
        elif ano_jubilacion == 2026:
            # 2026: 66 años 10 meses o 65 con 38 años 3 meses cotizados
            if anos_cotizados >= 38.25:  # 38 años 3 meses
                return 65.0
            else:
                return 66.833  # 66 años 10 meses
        elif ano_jubilacion == 2025:
            # 2025: 66 años 8 meses o 65 con 38 años 3 meses cotizados
            if anos_cotizados >= 38.25:  # 38 años 3 meses
                return 65.0
            else:
                return 66.667  # 66 años 8 meses
        elif ano_jubilacion == 2024:
            # 2024: 66 años 6 meses o 65 con 38 años 3 meses cotizados
            if anos_cotizados >= 38.25:  # 38 años 3 meses
                return 65.0
            else:
                return 66.5  # 66 años 6 meses
        else:
            # Antes de 2024: usar reglas anteriores (simplificado)
            return 65.0
    
    def _calcular_edad_jubilacion(self, fecha_nacimiento, fecha_jubilacion) -> float:
        """Calcular edad en años (365 días exactos)"""
        diferencia = fecha_jubilacion - fecha_nacimiento
        return diferencia.days / 365.0
    
    def _dias_a_anos(self, dias: int) -> float:
        """Convertir días cotizados a años (365 días exactos)"""
        return dias / 365.0 