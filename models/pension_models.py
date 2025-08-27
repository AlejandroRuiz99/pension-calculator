"""
Modelos de datos para el sistema de simulación de pensiones de jubilación
Basado en la normativa española vigente
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import date
from decimal import Decimal


class TipoJubilacion(str, Enum):
    """Tipos de jubilación soportados por el sistema"""
    ORDINARIA = "ordinaria"
    ANTICIPADA_INVOLUNTARIA = "anticipada_involuntaria"
    ANTICIPADA_VOLUNTARIA = "anticipada_voluntaria"
    PARCIAL = "parcial"
    DEMORADA = "demorada"


class Sexo(str, Enum):
    """Sexo del solicitante"""
    MASCULINO = "M"
    FEMENINO = "F"


class DatosAnticipadaInvoluntaria(BaseModel):
    """Datos específicos para jubilación anticipada involuntaria - SIMPLIFICADO"""
    # Sin campos específicos - simplificado según requerimientos
    pass


class DatosAnticipadaVoluntaria(BaseModel):
    """Datos específicos para jubilación anticipada voluntaria - SIMPLIFICADO"""
    # Sin campos específicos - simplificado según requerimientos
    pass


class DatosParcial(BaseModel):
    """Datos específicos para jubilación parcial"""
    porcentaje_reduccion_jornada: float = Field(..., ge=25, le=75, description="Porcentaje de reducción de jornada")
    contrato_relevo: bool = Field(False, description="Si existe contrato de relevo")
    salario_compatible: Optional[float] = Field(None, ge=0, description="Salario compatible durante jubilación parcial")
    antiguedad_empresa_anios: Optional[float] = Field(None, ge=0, description="Antigüedad en la empresa en años")
    base_cotizacion_relevista_pct: Optional[float] = Field(None, ge=0, le=100, description="% de la base del relevista respecto a la media del parcial (mín. 65%)")
    mantenimiento_relevo_meses: Optional[int] = Field(None, ge=0, description="Meses de mantenimiento del contrato de relevo (mín. 24)")


class DatosDemorada(BaseModel):
    """Datos específicos para jubilación demorada"""
    meses_retraso: int = Field(..., ge=1, description="Meses de retraso respecto a edad ordinaria")
    opcion_incremento: str = Field("porcentual", description="Tipo de incremento elegido")
    
    @validator('opcion_incremento')
    def validar_opcion_incremento(cls, v):
        opciones_validas = ["porcentual", "tanto_alzado", "mixto"]
        if v not in opciones_validas:
            raise ValueError(f"Opción de incremento no válida: {v}")
        return v


class SolicitudPension(BaseModel):
    """Solicitud de simulación de pensión de jubilación"""
    
    # Datos básicos del solicitante
    fecha_nacimiento: date = Field(..., description="Fecha de nacimiento del solicitante")
    fecha_jubilacion_deseada: date = Field(..., description="Fecha deseada de jubilación")
    sexo: Sexo = Field(..., description="Sexo del solicitante")
    
    # Datos de cotización
    carencia_generica: int = Field(..., ge=0, description="Días totales cotizados")
    carencia_especifica: int = Field(..., ge=0, description="Días cotizados en últimos 15 años")
    base_reguladora: Decimal = Field(..., ge=0, description="Base reguladora calculada en euros")
    
    # Tipo de jubilación
    tipo_jubilacion: TipoJubilacion = Field(..., description="Tipo de jubilación solicitada")
    
    # Datos específicos según tipo de jubilación (simplificados)
    datos_anticipada_involuntaria: Optional[DatosAnticipadaInvoluntaria] = None
    datos_anticipada_voluntaria: Optional[DatosAnticipadaVoluntaria] = None
    datos_parcial: Optional[DatosParcial] = None
    datos_demorada: Optional[DatosDemorada] = None
    
    # Datos adicionales
    otras_rentas_anuales: Decimal = Field(default=Decimal('0'), ge=0, description="Otras rentas anuales del solicitante")
    
    @validator('fecha_jubilacion_deseada')
    def validar_fecha_jubilacion(cls, v, values):
        if 'fecha_nacimiento' in values and v <= values['fecha_nacimiento']:
            raise ValueError("La fecha de jubilación debe ser posterior a la fecha de nacimiento")
        return v
    
    @validator('carencia_especifica')
    def validar_carencia_especifica(cls, v, values):
        if 'carencia_generica' in values and v > values['carencia_generica']:
            raise ValueError("La carencia específica no puede ser mayor que la genérica")
        return v


class ErrorValidacion(BaseModel):
    """Error de validación específico"""
    codigo: str = Field(..., description="Código del error")
    mensaje: str = Field(..., description="Mensaje descriptivo del error")
    regla_aplicada: str = Field(..., description="Regla que genera el error")


class ResultadoValidacion(BaseModel):
    """Resultado de la validación de requisitos"""
    es_valido: bool = Field(..., description="Si la solicitud es válida")
    errores: List[ErrorValidacion] = Field(default_factory=list, description="Lista de errores encontrados")
    advertencias: List[str] = Field(default_factory=list, description="Lista de advertencias")


class DetalleCalculo(BaseModel):
    """Detalle específico del cálculo de la pensión"""
    porcentaje_anos_cotizados: float = Field(..., description="Porcentaje según años cotizados")
    porcentaje_anticipacion_demora: float = Field(100.0, description="Porcentaje por anticipación o demora")
    pension_antes_topes: Decimal = Field(..., description="Pensión antes de aplicar topes")
    pension_minima_aplicable: Decimal = Field(..., description="Pensión mínima aplicable")
    pension_maxima_aplicable: Decimal = Field(..., description="Pensión máxima aplicable")
    complemento_minimos: Decimal = Field(default=Decimal('0'), description="Complemento a mínimos")
    pension_final: Decimal = Field(..., description="Pensión final tras aplicar todos los ajustes")
    
    # Datos específicos por tipo
    datos_especificos: Dict[str, Any] = Field(default_factory=dict, description="Datos específicos del tipo de jubilación")


class RespuestaSimulacion(BaseModel):
    """Respuesta completa de la simulación"""
    
    # Validación
    validacion: ResultadoValidacion = Field(..., description="Resultado de la validación")
    
    # Cálculo (solo si es válida)
    calculo: Optional[DetalleCalculo] = Field(None, description="Detalle del cálculo si es válida")
    
    # Información adicional
    edad_jubilacion_anos: Optional[float] = Field(None, description="Edad de jubilación en años")
    anos_cotizados: Optional[float] = Field(None, description="Años cotizados totales")
    
    # Reglas y observaciones
    reglas_aplicadas: List[str] = Field(default_factory=list, description="Lista de reglas aplicadas")
    observaciones: List[str] = Field(default_factory=list, description="Observaciones adicionales")
    
    # Información del sistema
    fecha_calculo: date = Field(default_factory=date.today, description="Fecha del cálculo")
    version_sistema: str = Field(default="1.0.0", description="Versión del sistema") 