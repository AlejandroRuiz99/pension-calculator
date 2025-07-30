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
        print(f"\n🔍 DEBUG: aplicar_topes")
        print(f"   - pension_calculada: {pension_calculada}")
        print(f"   - edad_jubilacion: {edad_jubilacion}")
        print(f"   - fecha_jubilacion: {solicitud.fecha_jubilacion_deseada}")
        
        # Obtener topes de configuración para el año de jubilación
        año_jubilacion = solicitud.fecha_jubilacion_deseada.year
        print(f"   - año_jubilacion: {año_jubilacion}")
        config_topes = self.config.get_topes_pensiones(año_jubilacion)
        
        # Tope máximo mensual (14 pagas anuales)
        pension_maxima_anual = Decimal(str(config_topes['pension_maxima']['anual']))
        pension_maxima_mensual = pension_maxima_anual / 14
        
        print(f"   - pension_maxima_anual: {pension_maxima_anual}")
        print(f"   - pension_maxima_mensual: {pension_maxima_mensual}")
        
        # Pensión mínima según edad
        if edad_jubilacion >= 65:
            pension_minima_anual = config_topes['pensiones_minimas']['con_65_mas']
        else:
            pension_minima_anual = config_topes['pensiones_minimas']['con_menos_65']
        
        pension_minima_mensual = Decimal(str(pension_minima_anual)) / 14
        
        # Aplicar tope máximo
        tope_maximo_aplicado = False
        pension_final = pension_calculada
        
        print(f"   - Comparación: {pension_calculada} > {pension_maxima_mensual} = {pension_calculada > pension_maxima_mensual}")
        
        if pension_calculada > pension_maxima_mensual:
            pension_final = pension_maxima_mensual
            tope_maximo_aplicado = True
            print(f"   ✅ TOPE MÁXIMO APLICADO: {pension_calculada} → {pension_final}")
            self.reglas_aplicadas.append(f"R103-MAX: Aplicado tope máximo (€{pension_maxima_mensual:.2f}/mes)")
        else:
            print(f"   ❌ TOPE MÁXIMO NO APLICADO - pensión dentro del límite")
        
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
        
        print(f"   📊 RESULTADO aplicar_topes:")
        print(f"      - pension_final: {pension_final}")
        print(f"      - complemento_minimos: {complemento_minimos}")
        print(f"      - tope_maximo_aplicado: {tope_maximo_aplicado}")
        
        return pension_final, complemento_minimos, tope_maximo_aplicado
    
    def aplicar_coeficientes_reductores(self, pension_base: Decimal, tipo_anticipada: str, 
                                       meses_anticipacion: int, anos_cotizados: float) -> Tuple[Decimal, float]:
        """
        Aplicar coeficientes reductores por anticipación usando valores exactos
        
        Args:
            pension_base: Pensión base antes de reducción
            tipo_anticipada: Tipo de anticipación ('involuntaria' o 'voluntaria')
            meses_anticipacion: Meses de anticipación
            anos_cotizados: Años cotizados totales
            
        Returns:
            Tupla con (pensión_reducida, porcentaje_final)
        """
        print(f"\n🔍 DEBUG: aplicar_coeficientes_reductores")
        print(f"   - pension_base: {pension_base}")
        print(f"   - tipo_anticipada: {tipo_anticipada}")
        print(f"   - meses_anticipacion: {meses_anticipacion}")
        print(f"   - anos_cotizados: {anos_cotizados}")
        
        if meses_anticipacion <= 0:
            print(f"   ⚠️  Sin anticipación, retornando 100%")
            return pension_base, 100.0
        
        # Obtener coeficientes exactos de la nueva configuración
        try:
            print(f"   📖 Obteniendo coeficientes de configuración...")
            coeficientes_mes = self.config.get_coeficiente_reductor_config(tipo_anticipada, anos_cotizados)
            print(f"   📊 Coeficientes disponibles: {list(coeficientes_mes.keys())}")
            
            # Buscar el coeficiente exacto para los meses de anticipación
            if meses_anticipacion in coeficientes_mes:
                reduccion_total = Decimal(str(coeficientes_mes[meses_anticipacion]))
                print(f"   ✅ Coeficiente exacto encontrado: {meses_anticipacion} meses = {reduccion_total}%")
            else:
                # Si no existe el valor exacto, usar el máximo disponible o 0
                max_meses = max(coeficientes_mes.keys()) if coeficientes_mes else 0
                print(f"   ⚠️  No hay coeficiente exacto para {meses_anticipacion} meses")
                print(f"   📝 Máximo disponible: {max_meses} meses")
                
                if meses_anticipacion > max_meses:
                    reduccion_total = Decimal(str(coeficientes_mes[max_meses])) if max_meses > 0 else Decimal('0')
                    print(f"   🔄 Usando máximo: {max_meses} meses = {reduccion_total}%")
                else:
                    reduccion_total = Decimal('0')
                    print(f"   🔄 Usando 0% por defecto")
                    
            # Aplicar reducción
            porcentaje_final = max(0, 100 - float(reduccion_total))
            pension_reducida = pension_base * Decimal(porcentaje_final / 100)
            
            # Determinar rango de años para el log
            if anos_cotizados < 38.5:
                rango_desc = "menos de 38.5 años"
            elif anos_cotizados < 41.5:
                rango_desc = "38.5-41.5 años"
            elif anos_cotizados < 44.5:
                rango_desc = "41.5-44.5 años"
            else:
                rango_desc = "44.5+ años"
                
            print(f"   💰 Resultado:")
            print(f"      - Reducción aplicada: {reduccion_total}%")
            print(f"      - Porcentaje final: {porcentaje_final}%")
            print(f"      - Pensión original: {pension_base}")
            print(f"      - Pensión reducida: {pension_reducida}")
            print(f"      - Rango cotización: {rango_desc}")
                
            self.reglas_aplicadas.append(f"R101: Coeficientes reductores {tipo_anticipada}: {meses_anticipacion} meses, {rango_desc} cotizados = -{reduccion_total:.2f}%")
            
            return pension_reducida, porcentaje_final
            
        except Exception as e:
            # Fallback en caso de error
            print(f"   ❌ ERROR: {str(e)}")
            print(f"   🔄 Usando fallback: pensión original, 100%")
            self.observaciones.append(f"Error aplicando coeficientes: {str(e)}")
            return pension_base, 100.0
    
    def aplicar_incrementos_demora(self, pension_base: Decimal, meses_demora: int, 
                                  anos_cotizados: float, solicitud: SolicitudPension) -> Tuple[Decimal, float]:
        """
        Aplicar incrementos por demora
        
        Args:
            pension_base: Pensión base antes de incremento
            meses_demora: Meses de demora
            anos_cotizados: Años cotizados totales
            solicitud: Datos de la solicitud
            
        Returns:
            Tupla con (pensión_incrementada, porcentaje_final)
        """
        if meses_demora <= 0:
            return pension_base, 100.0
        
        # Obtener configuración de demora para el año de jubilación
        año_jubilacion = solicitud.fecha_jubilacion_deseada.year
        config_topes = self.config.get_topes_pensiones(año_jubilacion)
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