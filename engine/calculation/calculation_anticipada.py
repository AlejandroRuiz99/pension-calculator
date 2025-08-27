"""
Módulo de cálculos específicos para Jubilaciones Anticipadas
Contiene las reglas de cálculo para anticipada involuntaria y voluntaria
"""

from decimal import Decimal
from typing import Tuple, Dict, Any
from models.pension_models import SolicitudPension, TipoJubilacion
from .calculation_rules import CalculationRules


class CalculationAnticipada(CalculationRules):
    """Clase que contiene los cálculos específicos para jubilaciones anticipadas"""
    
    def calcular(self, solicitud: SolicitudPension, edad_jubilacion: float, 
                porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """
        Calcular pensión específica para jubilación anticipada
        
        Returns:
            Tupla con (pensión_final, datos_específicos)
        """
        # Determinar si es involuntaria o voluntaria
        if solicitud.tipo_jubilacion == TipoJubilacion.ANTICIPADA_INVOLUNTARIA:
            return self._calcular_anticipada_involuntaria(
                solicitud, edad_jubilacion, porcentaje_base, pension_teorica
            )
        else:
            return self._calcular_anticipada_voluntaria(
                solicitud, edad_jubilacion, porcentaje_base, pension_teorica
            )
    
    def _calcular_anticipada_involuntaria(self, solicitud: SolicitudPension, edad_jubilacion: float,
                                        porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """Calcular pensión para jubilación anticipada involuntaria - SIMPLIFICADO"""
        
        # Calcular meses de anticipación
        meses_anticipacion = self._calcular_meses_anticipacion(solicitud, edad_jubilacion)
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        
        # Aplicar coeficientes reductores
        # Orden legal: si la pensión supera el tope máximo, aplicar coeficientes sobre el tope
        # Para decidir, obtenemos topes y comparamos
        topes = self.config.get_topes_pensiones(solicitud.fecha_jubilacion_deseada.year)
        tope_max_mensual = (Decimal(str(topes['pension_maxima']['anual'])) / 14)
        base_para_reductor = pension_teorica if pension_teorica <= tope_max_mensual else tope_max_mensual
        pension_reducida, porcentaje_final = self.aplicar_coeficientes_reductores(
            base_para_reductor, 'involuntaria', meses_anticipacion, anos_cotizados
        )
        
        self.reglas_aplicadas.append(f"R101-INV: Jubilación anticipada involuntaria")
        self.reglas_aplicadas.append(f"R101-INV: Meses de anticipación: {meses_anticipacion}")
        
        # Aplicar topes a la pensión ya reducida
        pension_final, complemento_minimos, tope_maximo_aplicado = self.aplicar_topes(
            pension_reducida, solicitud, edad_jubilacion
        )
        
        datos_especificos = {
            'tipo_anticipada': 'involuntaria',
            'meses_anticipacion': meses_anticipacion,
            'porcentaje_final': porcentaje_final,
            'pension_antes_topes': pension_reducida,
            'complemento_minimos': complemento_minimos,
            'tope_maximo_aplicado': tope_maximo_aplicado
        }
        
        return self.redondear_pension(pension_final), datos_especificos
    
    def _calcular_anticipada_voluntaria(self, solicitud: SolicitudPension, edad_jubilacion: float,
                                      porcentaje_base: float, pension_teorica: Decimal) -> Tuple[Decimal, Dict[str, Any]]:
        """Calcular pensión para jubilación anticipada voluntaria - SIMPLIFICADO"""
        
        # Calcular meses de anticipación
        meses_anticipacion = self._calcular_meses_anticipacion(solicitud, edad_jubilacion)
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        
        # Orden legal con tope
        topes = self.config.get_topes_pensiones(solicitud.fecha_jubilacion_deseada.year)
        tope_max_mensual = (Decimal(str(topes['pension_maxima']['anual'])) / 14)
        base_para_reductor = pension_teorica if pension_teorica <= tope_max_mensual else tope_max_mensual
        pension_reducida, porcentaje_final = self.aplicar_coeficientes_reductores(
            base_para_reductor, 'voluntaria', meses_anticipacion, anos_cotizados
        )
        
        self.reglas_aplicadas.append(f"R101-VOL: Jubilación anticipada voluntaria")
        self.reglas_aplicadas.append(f"R101-VOL: Meses de anticipación: {meses_anticipacion}")
        
        # Verificar que la pensión supera el mínimo exigido (R032)
        if not self._verifica_pension_minima_voluntaria(pension_reducida, edad_jubilacion, solicitud):
            self.observaciones.append("ADVERTENCIA: La pensión no supera el mínimo exigido para anticipada voluntaria (R032)")
        
        # Aplicar topes a la pensión ya reducida
        pension_final, complemento_minimos, tope_maximo_aplicado = self.aplicar_topes(
            pension_reducida, solicitud, edad_jubilacion
        )
        
        datos_especificos = {
            'tipo_anticipada': 'voluntaria',
            'meses_anticipacion': meses_anticipacion,
            'porcentaje_final': porcentaje_final,
            'pension_antes_topes': pension_reducida,
            'complemento_minimos': complemento_minimos,
            'tope_maximo_aplicado': tope_maximo_aplicado
        }
        
        return self.redondear_pension(pension_final), datos_especificos
    
    def _calcular_meses_anticipacion(self, solicitud: SolicitudPension, edad_jubilacion: float) -> int:
        """Calcular el número de meses de anticipación respecto a la edad ordinaria"""
        
        print(f"\n🔍 DEBUG: _calcular_meses_anticipacion")
        print(f"   - fecha_nacimiento: {solicitud.fecha_nacimiento}")
        print(f"   - fecha_jubilacion_deseada: {solicitud.fecha_jubilacion_deseada}")
        print(f"   - edad_jubilacion calculada: {edad_jubilacion}")
        
        # Obtener edad ordinaria teórica
        anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
        ano_jubilacion = solicitud.fecha_jubilacion_deseada.year
        
        print(f"   - anos_cotizados: {anos_cotizados}")
        print(f"   - ano_jubilacion: {ano_jubilacion}")
        
        # Calcular edad ordinaria según año y cotización
        edad_ordinaria_anos = self._obtener_edad_ordinaria_teorica(ano_jubilacion, anos_cotizados)
        
        print(f"   - edad_ordinaria calculada: {edad_ordinaria_anos} años")
        
        # Calcular fecha teórica de jubilación ordinaria
        from dateutil.relativedelta import relativedelta
        import math
        
        # Convertir edad ordinaria a años y meses
        anos_completos = int(edad_ordinaria_anos)
        meses_adicionales = int((edad_ordinaria_anos - anos_completos) * 12)
        
        print(f"   - edad_ordinaria desglosada: {anos_completos} años, {meses_adicionales} meses")
        
        # Fecha teórica de jubilación ordinaria
        fecha_jubilacion_ordinaria = solicitud.fecha_nacimiento + relativedelta(years=anos_completos, months=meses_adicionales)
        
        print(f"   - fecha_jubilacion_ordinaria calculada: {fecha_jubilacion_ordinaria}")
        
        # Calcular diferencia en meses entre fecha ordinaria y fecha deseada
        if fecha_jubilacion_ordinaria > solicitud.fecha_jubilacion_deseada:
            # Calcular meses de anticipación usando relativedelta para mayor precisión
            diferencia = relativedelta(fecha_jubilacion_ordinaria, solicitud.fecha_jubilacion_deseada)
            meses_anticipacion = diferencia.years * 12 + diferencia.months
            
            # Si hay días restantes, redondear hacia arriba para ser conservador
            if diferencia.days > 0:
                meses_anticipacion += 1
        else:
            meses_anticipacion = 0
        
        print(f"   - diferencia_relativedelta: {relativedelta(fecha_jubilacion_ordinaria, solicitud.fecha_jubilacion_deseada) if fecha_jubilacion_ordinaria > solicitud.fecha_jubilacion_deseada else 'Sin anticipación'}")
        print(f"   - meses_anticipacion (final): {meses_anticipacion}")
        
        resultado = max(0, meses_anticipacion)
        print(f"   📊 RESULTADO: {resultado} meses de anticipación")
        
        return resultado
    
    def _obtener_edad_ordinaria_teorica(self, ano_jubilacion: int, anos_cotizados: float) -> float:
        """Obtener la edad ordinaria teórica según año y cotización"""
        
        print(f"\n🔍 DEBUG: _obtener_edad_ordinaria_teorica")
        print(f"   - ano_jubilacion: {ano_jubilacion}")
        print(f"   - anos_cotizados: {anos_cotizados}")
        
        if ano_jubilacion >= 2027:
            # A partir de 2027: 67 años o 65 con 38.5 años cotizados
            if anos_cotizados >= 38.5:
                resultado = 65.0
                print(f"   ✅ 2027+: 65 años (38.5+ años cotizados)")
            else:
                resultado = 67.0
                print(f"   ✅ 2027+: 67 años (<38.5 años cotizados)")
        elif ano_jubilacion == 2026:
            # 2026: 66 años 10 meses o 65 con 38 años 3 meses cotizados
            if anos_cotizados >= 38.25:  # 38 años 3 meses
                resultado = 65.0
                print(f"   ✅ 2026: 65 años (38.25+ años cotizados)")
            else:
                resultado = 66.833  # 66 años 10 meses
                print(f"   ✅ 2026: 66.833 años (66 años 10 meses, <38.25 años cotizados)")
        elif ano_jubilacion == 2025:
            # 2025: 66 años 8 meses o 65 con 38 años 3 meses cotizados
            if anos_cotizados >= 38.25:  # 38 años 3 meses
                resultado = 65.0
                print(f"   ✅ 2025: 65 años (38.25+ años cotizados)")
            else:
                resultado = 66.667  # 66 años 8 meses
                print(f"   ✅ 2025: 66.667 años (66 años 8 meses, <38.25 años cotizados)")
        elif ano_jubilacion == 2024:
            # 2024: 66 años 6 meses o 65 con 38 años 3 meses cotizados
            if anos_cotizados >= 38.25:  # 38 años 3 meses
                resultado = 65.0
                print(f"   ✅ 2024: 65 años (38.25+ años cotizados)")
            else:
                resultado = 66.5  # 66 años 6 meses
                print(f"   ✅ 2024: 66.5 años (66 años 6 meses, <38.25 años cotizados)")
        else:
            # Antes de 2024: usar reglas anteriores (simplificado)
            resultado = 65.0
            print(f"   ✅ <2024: 65 años (reglas anteriores)")
            
        print(f"   📊 EDAD ORDINARIA: {resultado} años")
        return resultado
    
    def _verifica_pension_minima_voluntaria(self, pension_calculada: Decimal, edad_jubilacion: float, solicitud: SolicitudPension) -> bool:
        """
        Verificar si la pensión supera el mínimo exigido para anticipada voluntaria
        Regla R032: La pensión debe superar la mínima que correspondería a edad ordinaria
        """
        # Obtener pensión mínima aplicable para el año de jubilación
        año_jubilacion = solicitud.fecha_jubilacion_deseada.year
        config_topes = self.config.get_topes_pensiones(año_jubilacion)
        
        # Usar pensión mínima según edad (simplificado)
        if edad_jubilacion >= 65:
            pension_minima_anual = config_topes['pensiones_minimas']['con_65_mas']
        else:
            pension_minima_anual = config_topes['pensiones_minimas']['con_menos_65']
        
        # Comparación en 14 pagas (criterio SS)
        pension_minima_mensual = Decimal(str(pension_minima_anual)) / 14
        
        # La pensión debe superar este mínimo
        supera_minimo = pension_calculada > pension_minima_mensual
        
        if supera_minimo:
            self.reglas_aplicadas.append(f"R032: Pensión supera mínimo exigido (€{pension_calculada:.2f} > €{pension_minima_mensual:.2f})")
        
        return supera_minimo
    
    def _dias_a_anos(self, dias: int) -> float:
        """Convertir días cotizados a años (365 días exactos)"""
        return dias / 365.0 