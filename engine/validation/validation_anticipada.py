"""
Validaciones específicas para Jubilaciones Anticipadas
Contiene las reglas de validación para anticipada involuntaria y voluntaria
"""

from typing import List
from models.pension_models import SolicitudPension, ErrorValidacion, TipoJubilacion
from config.config_manager import ConfigManager


class ValidationAnticipada:
    """Validaciones específicas para jubilaciones anticipadas"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self.reglas_aplicadas: List[str] = []
        self.observaciones: List[str] = []
    
    def validar(self, solicitud: SolicitudPension) -> List[ErrorValidacion]:
        """Validar requisitos específicos de jubilaciones anticipadas"""
        if solicitud.tipo_jubilacion == TipoJubilacion.ANTICIPADA_INVOLUNTARIA:
            return self._validar_anticipada_involuntaria(solicitud)
        elif solicitud.tipo_jubilacion == TipoJubilacion.ANTICIPADA_VOLUNTARIA:
            return self._validar_anticipada_voluntaria(solicitud)
        else:
            return []
    
    def _validar_anticipada_involuntaria(self, solicitud: SolicitudPension) -> List[ErrorValidacion]:
        """Validar requisitos específicos de jubilación anticipada involuntaria - SIMPLIFICADO"""
        errores = []
        
        edad_jubilacion = self._calcular_edad_jubilacion(
            solicitud.fecha_nacimiento, 
            solicitud.fecha_jubilacion_deseada
        )
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        
        # R021: Mínimo 33 años cotizados
        if anos_cotizados < 33:
            errores.append(ErrorValidacion(
                codigo="E021",
                mensaje=f"Carencia insuficiente para anticipada involuntaria: {anos_cotizados:.1f} años (mínimo 33 años)",
                regla_aplicada="R021"
            ))
        else:
            self.reglas_aplicadas.append(f"R021: Carencia válida para anticipada involuntaria ({anos_cotizados:.1f} años ≥ 33 años)")
        
        # R020: Máximo 4 años de anticipación
        config_edades = self.config.get_edades_jubilacion()
        ano_jubilacion = solicitud.fecha_jubilacion_deseada.year
        edad_ordinaria = self._obtener_edad_ordinaria(ano_jubilacion, anos_cotizados, config_edades)
        
        anticipacion_anos = edad_ordinaria - edad_jubilacion
        if anticipacion_anos > 4:
            errores.append(ErrorValidacion(
                codigo="E020",
                mensaje=f"Anticipación excesiva: {anticipacion_anos:.1f} años (máximo 4 años)",
                regla_aplicada="R020"
            ))
        else:
            self.reglas_aplicadas.append(f"R020: Anticipación válida ({anticipacion_anos:.1f} años ≤ 4 años)")
        
        # ELIMINADAS: validaciones de causa_cese y meses_inscrito_desempleo (simplificado)
        
        return errores
    
    def _validar_anticipada_voluntaria(self, solicitud: SolicitudPension) -> List[ErrorValidacion]:
        """Validar requisitos específicos de jubilación anticipada voluntaria - SIMPLIFICADO"""
        errores = []
        
        edad_jubilacion = self._calcular_edad_jubilacion(
            solicitud.fecha_nacimiento, 
            solicitud.fecha_jubilacion_deseada
        )
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        
        # R031: Mínimo 35 años cotizados
        if anos_cotizados < 35:
            errores.append(ErrorValidacion(
                codigo="E031",
                mensaje=f"Carencia insuficiente para anticipada voluntaria: {anos_cotizados:.1f} años (mínimo 35 años)",
                regla_aplicada="R031"
            ))
        else:
            self.reglas_aplicadas.append(f"R031: Carencia válida para anticipada voluntaria ({anos_cotizados:.1f} años ≥ 35 años)")
        
        # R030: Máximo 2 años de anticipación
        config_edades = self.config.get_edades_jubilacion()
        ano_jubilacion = solicitud.fecha_jubilacion_deseada.year
        edad_ordinaria = self._obtener_edad_ordinaria(ano_jubilacion, anos_cotizados, config_edades)
        
        anticipacion_anos = edad_ordinaria - edad_jubilacion
        if anticipacion_anos > 2:
            errores.append(ErrorValidacion(
                codigo="E030",
                mensaje=f"Anticipación excesiva: {anticipacion_anos:.1f} años (máximo 2 años)",
                regla_aplicada="R030"
            ))
        else:
            self.reglas_aplicadas.append(f"R030: Anticipación válida ({anticipacion_anos:.1f} años ≤ 2 años)")
        
        # ELIMINADA: validación de penalización_aplicable (simplificado)
        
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