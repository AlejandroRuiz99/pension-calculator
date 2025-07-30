"""
Clase base para las reglas de cálculo de pensiones
Contiene funcionalidad común para todos los tipos de jubilación
"""

from typing import List, Tuple, Dict, Any
from decimal import Decimal, ROUND_HALF_UP
from abc import ABC, abstractmethod

from models.pension_models import SolicitudPension
from config.config_manager import ConfigManager


class CalculationRules(ABC):
    """
    Clase base abstracta para cálculos de pensiones
    Define la interfaz común y funcionalidad compartida
    """
    
    def __init__(self, config_manager: ConfigManager):
        """Inicializar con configuración"""
        self.config = config_manager
        self.reglas_aplicadas: List[str] = []
        self.observaciones: List[str] = []
    
    @abstractmethod
    def calcular(self, solicitud: SolicitudPension, edad_jubilacion: float, 
                porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """
        Método abstracto que debe implementar cada tipo de jubilación
        
        Args:
            solicitud: Datos de la solicitud
            edad_jubilacion: Edad de jubilación en años
            porcentaje_base: Porcentaje según años cotizados
            pension_teorica: Pensión antes de aplicar coeficientes específicos
            
        Returns:
            Tupla con (pensión_final, datos_específicos)
        """
        pass
    
    def aplicar_topes(self, pension_calculada: Decimal, solicitud: SolicitudPension, 
                     edad_jubilacion: float) -> Tuple[Decimal, Decimal, bool]:
        """
        Aplicar topes máximo y mínimo, calcular complemento a mínimos
        
        Args:
            pension_calculada: Pensión calculada antes de topes
            solicitud: Datos de la solicitud
            edad_jubilacion: Edad de jubilación
            
        Returns:
            Tupla con (pensión_final, complemento_mínimos, tope_máximo_aplicado)
        """
        # Obtener topes de configuración
        config_topes = self.config.get_topes_pensiones()
        
        # Tope máximo mensual (14 pagas anuales)
        pension_maxima_anual = Decimal(str(config_topes['pension_maxima']['anual']))
        pension_maxima_mensual = pension_maxima_anual / 14
        
        # Pensión mínima según edad
        if edad_jubilacion >= 65:
            pension_minima_anual = config_topes['pensiones_minimas']['sin_conyuge_65_mas']
        else:
            pension_minima_anual = config_topes['pensiones_minimas']['sin_conyuge_menos_65']
        
        pension_minima_mensual = Decimal(str(pension_minima_anual)) / 14
        
        # Aplicar tope máximo
        tope_maximo_aplicado = False
        pension_final = pension_calculada
        
        if pension_calculada > pension_maxima_mensual:
            pension_final = pension_maxima_mensual
            tope_maximo_aplicado = True
            self.reglas_aplicadas.append(f"R103-MAX: Aplicado tope máximo (€{pension_maxima_mensual:.2f}/mes)")
        
        # Calcular complemento a mínimos si procede
        complemento_minimos = Decimal('0')
        
        if pension_final < pension_minima_mensual:
            # Verificar límite de ingresos para complemento a mínimos
            limite_ingresos = Decimal(str(config_topes['limites_ingresos_complemento']['general']))
            
            if solicitud.otras_rentas_anuales <= limite_ingresos:
                complemento_minimos = pension_minima_mensual - pension_final
                pension_final = pension_minima_mensual
                self.reglas_aplicadas.append(f"R103-MIN: Aplicado complemento a mínimos (€{complemento_minimos:.2f}/mes)")
            else:
                self.observaciones.append(f"No se aplica complemento a mínimos por exceso de otras rentas (€{solicitud.otras_rentas_anuales:.2f}/año > €{limite_ingresos:.2f}/año)")
        
        return pension_final, complemento_minimos, tope_maximo_aplicado
    
    def aplicar_coeficientes_reductores(self, pension_base: Decimal, tipo_anticipada: str, 
                                       meses_anticipacion: int, anos_cotizados: float) -> Tuple[Decimal, float]:
        """
        Aplicar coeficientes reductores por anticipación
        
        Args:
            pension_base: Pensión base antes de reducción
            tipo_anticipada: Tipo de anticipación ('involuntaria' o 'voluntaria')
            meses_anticipacion: Meses de anticipación
            anos_cotizados: Años cotizados totales
            
        Returns:
            Tupla con (pensión_reducida, porcentaje_final)
        """
        if meses_anticipacion <= 0:
            return pension_base, 100.0
        
        # Obtener coeficientes de configuración
        config_coeficientes = self.config.get_coeficientes_reductores()
        
        # Seleccionar tabla según tipo
        if tipo_anticipada == 'involuntaria':
            tabla = config_coeficientes['anticipada_involuntaria']
        else:
            tabla = config_coeficientes['anticipada_voluntaria']
        
        # Determinar rango de años cotizados
        rango_anos = self._obtener_rango_anos_cotizados(anos_cotizados, tabla)
        
        # Calcular reducción total
        reduccion_total = Decimal('0')
        
        for mes in range(1, meses_anticipacion + 1):
            # Obtener coeficiente para este mes
            coeficiente_mes = self._obtener_coeficiente_mes(mes, rango_anos, tabla)
            reduccion_total += Decimal(str(coeficiente_mes))
        
        # Aplicar reducción
        porcentaje_final = max(0, 100 - float(reduccion_total))
        pension_reducida = pension_base * Decimal(porcentaje_final / 100)
        
        self.reglas_aplicadas.append(f"R101: Coeficientes reductores {tipo_anticipada}: {meses_anticipacion} meses = -{reduccion_total:.2f}%")
        
        return pension_reducida, porcentaje_final
    
    def aplicar_incrementos_demora(self, pension_base: Decimal, meses_demora: int, 
                                  anos_cotizados: float) -> Tuple[Decimal, float]:
        """
        Aplicar incrementos por demora
        
        Args:
            pension_base: Pensión base antes de incremento
            meses_demora: Meses de demora
            anos_cotizados: Años cotizados totales
            
        Returns:
            Tupla con (pensión_incrementada, porcentaje_final)
        """
        if meses_demora <= 0:
            return pension_base, 100.0
        
        # Obtener configuración de demora
        config_topes = self.config.get_topes_pensiones()
        incremento_anual = config_topes['demora']['incremento_anual']
        incremento_44_5_anos = config_topes['demora']['incremento_44_5_años']
        
        # Calcular incremento base (4% por año)
        anos_demora = meses_demora / 12.0
        incremento_base = anos_demora * incremento_anual
        
        # Incremento adicional si tenía 44.5+ años cotizados a edad ordinaria
        incremento_adicional = 0.0
        if anos_cotizados >= 44.5:
            incremento_adicional = incremento_44_5_anos
            self.reglas_aplicadas.append(f"R102-ADD: Incremento adicional por 44.5+ años cotizados: +{incremento_adicional}%")
        
        # Incremento total
        incremento_total = incremento_base + incremento_adicional
        porcentaje_final = 100 + incremento_total
        
        pension_incrementada = pension_base * Decimal(porcentaje_final / 100)
        
        self.reglas_aplicadas.append(f"R102: Incremento por demora: {meses_demora} meses = +{incremento_total:.2f}%")
        
        return pension_incrementada, porcentaje_final
    
    def redondear_pension(self, pension: Decimal) -> Decimal:
        """
        Redondear pensión a céntimos según normativa
        
        Args:
            pension: Pensión a redondear
            
        Returns:
            Pensión redondeada
        """
        return pension.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    def _obtener_rango_anos_cotizados(self, anos_cotizados: float, tabla: Dict[str, Any]) -> str:
        """Determinar el rango de años cotizados para obtener coeficientes"""
        # Implementación simplificada - en la práctica sería más compleja
        if anos_cotizados >= 44.5:
            return "44_5_mas"
        elif anos_cotizados >= 42:
            return "42_a_44_5"
        elif anos_cotizados >= 38.5:
            return "38_5_a_42"
        elif anos_cotizados >= 35:
            return "35_a_38_5"
        else:
            return "menos_35"
    
    def _obtener_coeficiente_mes(self, mes: int, rango_anos: str, tabla: Dict[str, Any]) -> float:
        """Obtener coeficiente reductor para un mes específico"""
        # Implementación simplificada
        # En la práctica, esto consultaría las tablas detalladas
        
        # Coeficientes aproximados para anticipada voluntaria
        if "voluntaria" in str(tabla):
            if rango_anos == "44_5_mas":
                return 0.19  # % por mes
            elif rango_anos == "42_a_44_5":
                return 0.21
            else:
                return 0.23
        else:
            # Anticipada involuntaria (más favorable)
            if rango_anos == "44_5_mas":
                return 0.17
            elif rango_anos == "42_a_44_5":
                return 0.19
            else:
                return 0.21
    
    def _calcular_pension_parcial(self, pension_teorica: Decimal, porcentaje_reduccion: float) -> Decimal:
        """
        Calcular pensión parcial según porcentaje de reducción de jornada
        
        Args:
            pension_teorica: Pensión que correspondería a jubilación completa
            porcentaje_reduccion: Porcentaje de reducción de jornada
            
        Returns:
            Pensión parcial correspondiente
        """
        # En jubilación parcial se cobra el porcentaje correspondiente a la reducción
        pension_parcial = pension_teorica * Decimal(porcentaje_reduccion / 100)
        
        self.reglas_aplicadas.append(f"R104-PAR: Pensión parcial ({porcentaje_reduccion}% de jornada)")
        
        return pension_parcial 