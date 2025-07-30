"""
Módulo de cálculos específicos para Jubilación Parcial
Contiene las reglas de cálculo específicas del tipo 'parcial'
"""

from decimal import Decimal
from typing import Tuple, Dict, Any
from models.pension_models import SolicitudPension
from .calculation_rules import CalculationRules


class CalculationParcial(CalculationRules):
    """Clase que contiene los cálculos específicos para jubilación parcial"""
    
    def calcular(self, solicitud: SolicitudPension, edad_jubilacion: float, 
                porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """
        Calcular pensión específica para jubilación parcial
        
        Returns:
            Tupla con (pensión_final, datos_específicos)
        """
        if not solicitud.datos_parcial:
            raise ValueError("Faltan datos específicos de jubilación parcial")
        
        # R104-PAR: Calcular pensión parcial específica
        porcentaje_reduccion = solicitud.datos_parcial.porcentaje_reduccion_jornada
        pension_base = self._calcular_pension_parcial(pension_teorica, porcentaje_reduccion)
        
        # Aplicar topes
        pension_final, complemento_minimos, tope_maximo_aplicado = self.aplicar_topes(
            pension_base, solicitud, edad_jubilacion
        )
        
        datos_especificos = {
            'porcentaje_pension_parcial': porcentaje_reduccion,
            'pension_antes_topes': pension_base,
            'complemento_minimos': complemento_minimos,
            'tope_maximo_aplicado': tope_maximo_aplicado
        }
        
        return self.redondear_pension(pension_final), datos_especificos
    
    def _calcular_pension_parcial(self, pension_base: Decimal, porcentaje_reduccion: float) -> Decimal:
        """
        R104-PAR: Calcular pensión específica para jubilación parcial
        Pensión proporcional a la reducción de jornada
        
        Args:
            pension_base: Pensión que correspondería a jubilación completa
            porcentaje_reduccion: Porcentaje de reducción de jornada
            
        Returns:
            Pensión parcial correspondiente
        """
        self.reglas_aplicadas.append(f"R104-PAR: Pensión parcial {porcentaje_reduccion}% por reducción jornada")
        return pension_base * Decimal(porcentaje_reduccion / 100) 