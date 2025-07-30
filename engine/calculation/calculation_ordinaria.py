"""
Módulo de cálculos específicos para Jubilación Ordinaria
Contiene las reglas de cálculo específicas del tipo 'ordinaria'
"""

from decimal import Decimal
from typing import Tuple, Dict, Any
from models.pension_models import SolicitudPension
from .calculation_rules import CalculationRules


class CalculationOrdinaria(CalculationRules):
    """Clase que contiene los cálculos específicos para jubilación ordinaria"""
    
    def calcular(self, solicitud: SolicitudPension, edad_jubilacion: float, 
                porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """
        Calcular pensión específica para jubilación ordinaria
        
        Returns:
            Tupla con (pensión_final, datos_específicos)
        """
        # En jubilación ordinaria, no hay coeficientes reductores ni incrementos
        # La pensión base es la pensión teórica
        pension_base = pension_teorica
        
        self.reglas_aplicadas.append(f"R100-ORD: Jubilación ordinaria sin coeficientes adicionales")
        self.reglas_aplicadas.append(f"R100-ORD: Porcentaje aplicado: {porcentaje_base}%")
        
        # Aplicar topes
        pension_final, complemento_minimos, tope_maximo_aplicado = self.aplicar_topes(
            pension_base, solicitud, edad_jubilacion
        )
        
        datos_especificos = {
            'pension_antes_topes': pension_base,
            'complemento_minimos': complemento_minimos,
            'tope_maximo_aplicado': tope_maximo_aplicado
        }
        
        return self.redondear_pension(pension_final), datos_especificos 