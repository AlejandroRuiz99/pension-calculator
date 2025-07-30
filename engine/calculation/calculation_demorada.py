"""
Módulo de cálculos específicos para Jubilación Demorada
Contiene las reglas de cálculo específicas del tipo 'demorada'
"""

from decimal import Decimal
from typing import Tuple, Dict, Any
from models.pension_models import SolicitudPension
from .calculation_rules import CalculationRules


class CalculationDemorada(CalculationRules):
    """Clase que contiene los cálculos específicos para jubilación demorada"""
    
    def calcular(self, solicitud: SolicitudPension, edad_jubilacion: float, 
                porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """
        Calcular pensión específica para jubilación demorada
        
        Returns:
            Tupla con (pensión_final, datos_específicos)
        """
        if not solicitud.datos_demorada:
            raise ValueError("Faltan datos específicos de jubilación demorada")
        
        # Obtener meses de retraso
        meses_demora = solicitud.datos_demorada.meses_retraso
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        
        # R102: Aplicar incrementos por demora
        pension_incrementada, porcentaje_final = self.aplicar_incrementos_demora(
            pension_teorica, meses_demora, anos_cotizados, solicitud
        )
        
        self.reglas_aplicadas.append(f"R102-DEM: Jubilación demorada")
        self.reglas_aplicadas.append(f"R102-DEM: Meses de demora: {meses_demora}")
        
        # Calcular tanto alzado si procede
        tanto_alzado = self._calcular_tanto_alzado(pension_teorica, meses_demora, solicitud.datos_demorada.opcion_incremento)
        
        # Aplicar topes
        pension_final, complemento_minimos, tope_maximo_aplicado = self.aplicar_topes(
            pension_incrementada, solicitud, edad_jubilacion
        )
        
        datos_especificos = {
            'meses_demora': meses_demora,
            'porcentaje_final': porcentaje_final,
            'pension_antes_topes': pension_incrementada,
            'complemento_minimos': complemento_minimos,
            'tope_maximo_aplicado': tope_maximo_aplicado,
            'tanto_alzado': tanto_alzado,
            'opcion_incremento': solicitud.datos_demorada.opcion_incremento
        }
        
        return self.redondear_pension(pension_final), datos_especificos
    
    def _calcular_tanto_alzado(self, pension_teorica: Decimal, meses_demora: int, opcion_incremento: str) -> Decimal:
        """
        Calcular tanto alzado por demora (opcional)
        
        Args:
            pension_teorica: Pensión teórica base
            meses_demora: Meses de demora
            opcion_incremento: Tipo de incremento elegido
            
        Returns:
            Importe del tanto alzado
        """
        tanto_alzado = Decimal('0')
        
        if opcion_incremento in ['tanto_alzado', 'mixto']:
            # Calcular tanto alzado: acumulación de pensiones no cobradas
            # Simplificado: pensión mensual × meses de demora
            tanto_alzado = pension_teorica * meses_demora
            
            self.reglas_aplicadas.append(f"R102-TA: Tanto alzado calculado: €{tanto_alzado:.2f}")
        
        return tanto_alzado
    
    def _dias_a_anos(self, dias: int) -> float:
        """Convertir días cotizados a años"""
        return dias / 365.0 