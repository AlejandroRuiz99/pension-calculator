"""
Reglas de validación para pensiones de jubilación
Coordinador principal que delega a validadores específicos por tipo
"""

from typing import List, Dict, Any
from datetime import date, datetime
from decimal import Decimal
import logging

from models.pension_models import (
    SolicitudPension, ResultadoValidacion, ErrorValidacion, TipoJubilacion
)
from config.config_manager import ConfigManager
from .validation_ordinaria import ValidationOrdinaria
from .validation_anticipada import ValidationAnticipada
from .validation_parcial import ValidationParcial
from .validation_demorada import ValidationDemorada

logger = logging.getLogger(__name__)


class ValidationRules:
    """
    Coordinador principal de validaciones que delega a validadores específicos
    """
    
    def __init__(self, config_manager: ConfigManager):
        """Inicializar validador con configuración"""
        self.config = config_manager
        self.reglas_aplicadas: List[str] = []
        self.observaciones: List[str] = []
        
        # Validadores específicos por tipo
        self.validadores = {
            TipoJubilacion.ORDINARIA: ValidationOrdinaria(config_manager),
            TipoJubilacion.ANTICIPADA_INVOLUNTARIA: ValidationAnticipada(config_manager),
            TipoJubilacion.ANTICIPADA_VOLUNTARIA: ValidationAnticipada(config_manager),
            TipoJubilacion.PARCIAL: ValidationParcial(config_manager),
            TipoJubilacion.DEMORADA: ValidationDemorada(config_manager)
        }
    
    def validar_solicitud(self, solicitud: SolicitudPension) -> ResultadoValidacion:
        """
        Validar una solicitud de pensión completa
        
        Args:
            solicitud: Datos de la solicitud
            
        Returns:
            ResultadoValidacion: Resultado de la validación
        """
        # Reiniciar estado
        self.reglas_aplicadas = []
        self.observaciones = []
        errores = []
        
        try:
            # 1. Validaciones generales (aplican a todos los tipos)
            errores.extend(self._validar_requisitos_generales(solicitud))
            
            # 2. Validaciones específicas según tipo
            validador = self.validadores.get(solicitud.tipo_jubilacion)
            if validador:
                errores_especificos = validador.validar(solicitud)
                errores.extend(errores_especificos)
                
                # Agregar reglas aplicadas del validador específico
                self.reglas_aplicadas.extend(validador.reglas_aplicadas)
                self.observaciones.extend(validador.observaciones)
            
            # 3. Crear resultado
            es_valido = len(errores) == 0
            
            if es_valido:
                self.observaciones.append("Todos los requisitos se cumplen correctamente")
            
            return ResultadoValidacion(
                es_valido=es_valido,
                errores=errores,
                advertencias=[]
            )
            
        except Exception as e:
            logger.error(f"Error en validación: {str(e)}")
            return ResultadoValidacion(
                es_valido=False,
                errores=[ErrorValidacion(
                    codigo="E999",
                    mensaje=f"Error interno: {str(e)}",
                    regla_aplicada="SYSTEM_ERROR"
                )]
            )
    
    def _validar_requisitos_generales(self, solicitud: SolicitudPension) -> List[ErrorValidacion]:
        """Validar requisitos que aplican a todos los tipos de jubilación"""
        errores = []
        
        # R001: Carencia genérica mínima (15 años) - CAMBIADO: >= en lugar de >
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        if anos_cotizados < 15:
            errores.append(ErrorValidacion(
                codigo="E001",
                mensaje=f"Carencia genérica insuficiente: {anos_cotizados:.1f} años (mínimo 15 años)",
                regla_aplicada="R001"
            ))
        else:
            self.reglas_aplicadas.append(f"R001: Carencia genérica válida ({anos_cotizados:.1f} años ≥ 15 años)")
        
        # R002: Carencia específica mínima (2 años en últimos 15) - CAMBIADO: >= en lugar de >
        anos_especificos = self._dias_a_anos(solicitud.carencia_especifica)
        if anos_especificos < 2:
            errores.append(ErrorValidacion(
                codigo="E002",
                mensaje=f"Carencia específica insuficiente: {anos_especificos:.1f} años (mínimo 2 años en últimos 15)",
                regla_aplicada="R002"
            ))
        else:
            self.reglas_aplicadas.append(f"R002: Carencia específica válida ({anos_especificos:.1f} años ≥ 2 años)")
        
        # Validar coherencia de fechas
        if solicitud.fecha_jubilacion_deseada <= solicitud.fecha_nacimiento:
            errores.append(ErrorValidacion(
                codigo="E003",
                mensaje="La fecha de jubilación debe ser posterior a la fecha de nacimiento",
                regla_aplicada="FECHAS"
            ))
        
        # Validar base reguladora
        if solicitud.base_reguladora <= 0:
            errores.append(ErrorValidacion(
                codigo="E004",
                mensaje="La base reguladora debe ser mayor que cero",
                regla_aplicada="BASE_REG"
            ))
        
        return errores
    
    def _calcular_edad_jubilacion(self, fecha_nacimiento: date, fecha_jubilacion: date) -> float:
        """Calcular edad en años (365 días exactos)"""
        diferencia = fecha_jubilacion - fecha_nacimiento
        return diferencia.days / 365.0
    
    def _dias_a_anos(self, dias: int) -> float:
        """Convertir días cotizados a años (365 días exactos)"""
        return dias / 365.0 