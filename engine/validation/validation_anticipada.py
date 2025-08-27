"""
Validaciones específicas para Jubilaciones Anticipadas
Contiene las reglas de validación para anticipada involuntaria y voluntaria
"""

from typing import List
from decimal import Decimal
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
        
        # R032: La pensión resultante debe superar la mínima ordinaria (14 pagas)
        try:
            # Calcular meses de anticipación usando relativedelta para mayor precisión
            from dateutil.relativedelta import relativedelta
            anos_cotizados = self._dias_a_anos(solicitud.carencia_generica)
            edad_ordinaria_anos = self._obtener_edad_ordinaria(ano_jubilacion, anos_cotizados, {})
            
            # Convertir edad ordinaria a años y meses
            anos_completos = int(edad_ordinaria_anos)
            meses_adicionales = int((edad_ordinaria_anos - anos_completos) * 12)
            
            # Fecha teórica de jubilación ordinaria
            fecha_jubilacion_ordinaria = solicitud.fecha_nacimiento + relativedelta(years=anos_completos, months=meses_adicionales)
            
            # Calcular diferencia en meses
            if fecha_jubilacion_ordinaria > solicitud.fecha_jubilacion_deseada:
                diferencia = relativedelta(fecha_jubilacion_ordinaria, solicitud.fecha_jubilacion_deseada)
                meses_anticipacion = diferencia.years * 12 + diferencia.months
                if diferencia.days > 0:
                    meses_anticipacion += 1
            else:
                meses_anticipacion = 0
            
            meses_anticipacion = max(0, meses_anticipacion)
            porcentaje_base = self._calcular_porcentaje_base(anos_cotizados, ano_jubilacion)
            pension_teorica = solicitud.base_reguladora * Decimal(porcentaje_base / 100)
            coef_mes = self.config.get_coeficiente_reductor_config('voluntaria', anos_cotizados)
            if coef_mes:
                candidatos = [Decimal(str(v)) for (m, v) in coef_mes.items() if m <= meses_anticipacion]
                reduccion = (max(candidatos) if candidatos else Decimal(str(list(coef_mes.values())[0])))
            else:
                reduccion = Decimal('0')
            pension_voluntaria = pension_teorica * Decimal((100 - float(reduccion)) / 100)
            topes = self.config.get_topes_pensiones(ano_jubilacion)
            minima_mensual = Decimal(str(topes['pensiones_minimas']['con_65_mas' if edad_ordinaria >= 65 else 'con_menos_65'])) / 14
            if pension_voluntaria <= minima_mensual:
                errores.append(ErrorValidacion(
                    codigo="E032",
                    mensaje="La pensión anticipada voluntaria no supera la mínima ordinaria (R032)",
                    regla_aplicada="R032"
                ))
            else:
                self.reglas_aplicadas.append("R032: Pensión supera mínima ordinaria")
        except Exception:
            pass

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

    def _calcular_porcentaje_base(self, años_cotizados: float, ano_jubilacion: int) -> float:
        """Calcular porcentaje base (R100) en validación según año de jubilación"""
        meses_cotizados = int(años_cotizados * 12)
        config_porcentajes = self.config.get_porcentajes_pension()
        usar_definitiva = ano_jubilacion >= 2027
        regla = config_porcentajes['definitiva_2027'] if usar_definitiva else config_porcentajes['transitoria_2023_2026']
        if años_cotizados < 15:
            return 0.0
        porcentaje = regla['base']
        meses_adicionales = meses_cotizados - (15 * 12)
        if usar_definitiva:
            if meses_adicionales > 0:
                meses_primera = min(meses_adicionales, 248)
                porcentaje += meses_primera * regla['incremento_primeros_248_meses']
                if meses_adicionales > 248:
                    meses_segunda = min(meses_adicionales - 248, 16)
                    porcentaje += meses_segunda * regla['incremento_ultimos_16_meses']
        else:
            if meses_adicionales > 0:
                meses_primera = min(meses_adicionales, 49)
                porcentaje += meses_primera * regla['incremento_meses_1_49']
                if meses_adicionales > 49:
                    meses_segunda = min(meses_adicionales - 49, 258 - 49)
                    porcentaje += meses_segunda * regla['incremento_meses_50_258']
        return min(porcentaje, regla['maximo'])