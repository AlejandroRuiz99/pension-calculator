"""
Motor principal de reglas para el cálculo de pensiones de jubilación
Sistema basado en reglas conforme a la normativa española
"""

from typing import Dict, List, Tuple
from datetime import date, datetime
from decimal import Decimal
import logging

from models.pension_models import (
    SolicitudPension, RespuestaSimulacion, ResultadoValidacion, 
    DetalleCalculo, ErrorValidacion, TipoJubilacion
)
from config.config_manager import config_manager
from .validation.validation_rules import ValidationRules
from .calculation.calculation_ordinaria import CalculationOrdinaria
from .calculation.calculation_anticipada import CalculationAnticipada
from .calculation.calculation_parcial import CalculationParcial
from .calculation.calculation_demorada import CalculationDemorada

logger = logging.getLogger(__name__)


class PensionRulesEngine:
    """
    Motor principal que orquesta la validación y cálculo de pensiones
    siguiendo las reglas de la normativa española
    """
    
    def __init__(self):
        """Inicializar el motor de reglas"""
        self.config = config_manager
        self.validation_rules = ValidationRules(config_manager)
        self.reglas_aplicadas: List[str] = []
        self.observaciones: List[str] = []
        
        # Calculadores específicos por tipo
        self.calculadores = {
            TipoJubilacion.ORDINARIA: CalculationOrdinaria(config_manager),
            TipoJubilacion.ANTICIPADA_INVOLUNTARIA: CalculationAnticipada(config_manager),
            TipoJubilacion.ANTICIPADA_VOLUNTARIA: CalculationAnticipada(config_manager),
            TipoJubilacion.PARCIAL: CalculationParcial(config_manager),
            TipoJubilacion.DEMORADA: CalculationDemorada(config_manager)
        }
    
    def simular_pension(self, solicitud: SolicitudPension) -> RespuestaSimulacion:
        """
        Ejecutar simulación completa de pensión
        
        Args:
            solicitud: Datos de la solicitud de pensión
            
        Returns:
            RespuestaSimulacion: Resultado completo de la simulación
        """
        logger.info(f"Iniciando simulación {solicitud.tipo_jubilacion.value}")
        
        # Reiniciar estado
        self.reglas_aplicadas = []
        self.observaciones = []
        
        try:
            # 1. Validar requisitos
            validacion = self._validar_requisitos(solicitud)
            
            # Calcular edad y años cotizados para información
            edad_jubilacion = self._calcular_edad_jubilacion(
                solicitud.fecha_nacimiento, 
                solicitud.fecha_jubilacion_deseada
            )
            anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
            
            respuesta = RespuestaSimulacion(
                validacion=validacion,
                edad_jubilacion_anos=edad_jubilacion,
                anos_cotizados=anos_cotizados,
                reglas_aplicadas=self.reglas_aplicadas.copy(),
                observaciones=self.observaciones.copy()
            )
            
            # 2. Si es válida, calcular pensión
            if validacion.es_valido:
                calculo = self._calcular_pension(solicitud, edad_jubilacion)
                respuesta.calculo = calculo
                
                # Actualizar reglas aplicadas del cálculo
                respuesta.reglas_aplicadas.extend(self.reglas_aplicadas[len(respuesta.reglas_aplicadas):])
                respuesta.observaciones.extend(self.observaciones[len(respuesta.observaciones):])
            
            logger.info(f"Simulación completada. Válida: {validacion.es_valido}")
            return respuesta
            
        except Exception as e:
            logger.error(f"Error en simulación: {str(e)}")
            raise
    
    def _validar_requisitos(self, solicitud: SolicitudPension) -> ResultadoValidacion:
        """Validar todos los requisitos según el tipo de jubilación"""
        try:
            # Delegar validación al módulo especializado
            validacion = self.validation_rules.validar_solicitud(solicitud)
            
            # Agregar reglas aplicadas por validación
            self.reglas_aplicadas.extend(self.validation_rules.reglas_aplicadas)
            self.observaciones.extend(self.validation_rules.observaciones)
            
            return validacion
            
        except Exception as e:
            logger.error(f"Error en validación: {str(e)}")
            return ResultadoValidacion(
                es_valido=False,
                errores=[ErrorValidacion(
                    codigo="E999",
                    mensaje=f"Error interno en validación: {str(e)}",
                    regla_aplicada="SYSTEM_ERROR"
                )]
            )
    
    def _calcular_pension(self, solicitud: SolicitudPension, edad_jubilacion: float) -> DetalleCalculo:
        """Calcular la pensión según el tipo de jubilación"""
        try:
            # 1. Calcular porcentaje base según años cotizados
            porcentaje_base = self._calcular_porcentaje_base(solicitud.carencia_generica, solicitud.fecha_jubilacion_deseada.year)
            
            # 2. Calcular pensión teórica
            pension_teorica = solicitud.base_reguladora * Decimal(porcentaje_base / 100)
            
            # 3. Aplicar cálculos específicos del tipo
            calculadora = self.calculadores[solicitud.tipo_jubilacion]
            pension_final, datos_especificos = calculadora.calcular(
                solicitud, edad_jubilacion, porcentaje_base, pension_teorica
            )
            
            # 4. Obtener topes aplicables
            topes = self._obtener_topes_aplicables(solicitud, edad_jubilacion)
            
            # 5. Crear detalle del cálculo
            detalle = DetalleCalculo(
                porcentaje_anos_cotizados=porcentaje_base,
                porcentaje_anticipacion_demora=datos_especificos.get('porcentaje_final', 100.0),
                pension_antes_topes=datos_especificos.get('pension_antes_topes', pension_teorica),
                pension_minima_aplicable=topes['minima'],
                pension_maxima_aplicable=topes['maxima'],
                complemento_minimos=datos_especificos.get('complemento_minimos', Decimal('0')),
                pension_final=pension_final,
                datos_especificos=datos_especificos
            )
            
            # Agregar reglas aplicadas por el calculadora
            self.reglas_aplicadas.extend(calculadora.reglas_aplicadas)
            self.observaciones.extend(calculadora.observaciones)
            
            return detalle
            
        except Exception as e:
            logger.error(f"Error en cálculo: {str(e)}")
            raise
    
    def _calcular_porcentaje_base(self, carencia_generica_dias: int, ano_jubilacion: int) -> float:
        """
        Calcular porcentaje según años cotizados
        Aplica reglas transitorias o definitivas según fecha
        """
        años_cotizados = self._dias_a_anos(carencia_generica_dias)
        meses_cotizados = int(años_cotizados * 12)
        
        # Obtener configuración de porcentajes
        config_porcentajes = self.config.get_porcentajes_pension()
        
        # Determinar si aplicar regla transitoria o definitiva
        usar_definitiva = ano_jubilacion >= 2027
        
        if usar_definitiva:
            # Regla definitiva (2027 en adelante)
            regla = config_porcentajes['definitiva_2027']
            self.reglas_aplicadas.append("R100-DEF: Aplicando porcentajes definitivos (2027+)")
        else:
            # Regla transitoria (2023-2026)
            regla = config_porcentajes['transitoria_2023_2026']
            self.reglas_aplicadas.append(f"R100-TRA: Aplicando porcentajes transitorios ({ano_jubilacion})")
        
        # Calcular porcentaje
        if años_cotizados < 15:
            return 0.0
        
        porcentaje = regla['base']  # 50%
        meses_adicionales = meses_cotizados - (15 * 12)  # Meses por encima de 15 años
        
        if usar_definitiva:
            # Definitiva: 0.19% primeros 248 meses, 0.18% siguientes 16 meses
            if meses_adicionales > 0:
                meses_primera_franja = min(meses_adicionales, 248)
                porcentaje += meses_primera_franja * regla['incremento_primeros_248_meses']
                
                if meses_adicionales > 248:
                    meses_segunda_franja = min(meses_adicionales - 248, 16)
                    porcentaje += meses_segunda_franja * regla['incremento_ultimos_16_meses']
        else:
            # Transitoria: 0.21% primeros 49 meses, 0.19% siguientes hasta 258
            if meses_adicionales > 0:
                meses_primera_franja = min(meses_adicionales, 49)
                porcentaje += meses_primera_franja * regla['incremento_meses_1_49']
                
                if meses_adicionales > 49:
                    meses_segunda_franja = min(meses_adicionales - 49, 258 - 49)
                    porcentaje += meses_segunda_franja * regla['incremento_meses_50_258']
        
        # Aplicar máximo
        porcentaje = min(porcentaje, regla['maximo'])
        
        self.reglas_aplicadas.append(f"R100: {años_cotizados:.1f} años = {porcentaje:.2f}%")
        
        return porcentaje
    
    def _obtener_topes_aplicables(self, solicitud: SolicitudPension, edad_jubilacion: float) -> Dict[str, Decimal]:
        """Obtener topes de pensión máxima y mínima aplicables"""
        # Obtener año de jubilación
        año_jubilacion = solicitud.fecha_jubilacion_deseada.year
        config_topes = self.config.get_topes_pensiones(año_jubilacion)
        
        # Tope máximo (14 pagas anuales)
        pension_maxima = Decimal(str(config_topes['pension_maxima']['anual'])) / 14
        
        # Pensión mínima según edad (14 pagas anuales)
        if edad_jubilacion >= 65:
            pension_minima_anual = config_topes['pensiones_minimas']['con_65_mas']
        else:
            pension_minima_anual = config_topes['pensiones_minimas']['con_menos_65']
        
        pension_minima = Decimal(str(pension_minima_anual)) / 14
        
        return {
            'maxima': pension_maxima,
            'minima': pension_minima
        }
    
    def _calcular_edad_jubilacion(self, fecha_nacimiento: date, fecha_jubilacion: date) -> float:
        """Calcular edad en años (365 días exactos)"""
        diferencia = fecha_jubilacion - fecha_nacimiento
        return diferencia.days / 365.0  # Cambiado de 365.25 a 365.0
    
    def _dias_a_anos(self, dias: int) -> float:
        """Convertir días cotizados a años (365 días exactos)"""
        return dias / 365.0
    
    def _anos_a_dias(self, anos: float) -> int:
        """Convertir años a días cotizados (365 días exactos)"""
        return int(anos * 365) 