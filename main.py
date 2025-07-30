"""
API FastAPI para el Simulador de Pensiones de Jubilación en España
Sistema basado en reglas conforme a la normativa oficial
"""

print("🚀 INICIANDO API CON NUEVOS COEFICIENTES - VERSION DEBUG")

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import Dict, Any
import logging

from models.pension_models import SolicitudPension, RespuestaSimulacion
from engine.pension_rules import PensionRulesEngine
from config.config_manager import config_manager

print("📦 Módulos importados correctamente")

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear la aplicación FastAPI
app = FastAPI(
    title="Simulador de Pensiones de Jubilación - España",
    description="""
    Sistema basado en reglas para el cálculo de pensiones de jubilación en España.
    
    **Tipos de jubilación soportados:**
    - Ordinaria
    - Anticipada Involuntaria  
    - Anticipada Voluntaria
    - Parcial (con y sin contrato de relevo)
    - Demorada
    
    **Basado en normativa oficial:**
    - Ley General de la Seguridad Social (LGSS)
    - Ley 21/2021 de garantía del poder adquisitivo de las pensiones
    - Real Decreto 35/2025 sobre limitación de cuantías y revalorización
    
    El sistema valida todos los requisitos legales antes de proceder al cálculo,
    aplicando las reglas específicas de cada modalidad de jubilación.
    """,
    version="1.0.0",
    contact={
        "name": "Sistema de Pensiones",
        "email": "soporte@pensiones.es"
    }
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios concretos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependencia para obtener el motor de reglas
def get_pension_engine() -> PensionRulesEngine:
    """Dependencia que proporciona una instancia del motor de reglas"""
    return PensionRulesEngine()

@app.get("/", tags=["General"])
async def root():
    """Endpoint raíz con información básica del sistema"""
    return {
        "mensaje": "Simulador de Pensiones de Jubilación - España",
        "version": "1.0.0",
        "tipos_jubilacion": [
            "ordinaria",
            "anticipada_involuntaria", 
            "anticipada_voluntaria",
            "parcial",
            "demorada"
        ],
        "documentacion": "/docs",
        "estado": "activo"
    }

@app.get("/health", tags=["General"])
async def health_check():
    """Endpoint para verificación de salud del servicio"""
    return {"status": "healthy", "service": "pension-calculator"}

@app.post("/simular-pension", response_model=RespuestaSimulacion, tags=["Simulación"])
async def simular_pension(
    solicitud: SolicitudPension,
    engine: PensionRulesEngine = Depends(get_pension_engine)
) -> RespuestaSimulacion:
    """
    **Simular el cálculo de una pensión de jubilación**
    
    Ejecuta la simulación completa aplicando todas las reglas de validación
    y cálculo correspondientes al tipo de jubilación solicitado.
    
    **Proceso:**
    1. Validación de requisitos generales (edad, cotización mínima)
    2. Validación específica según tipo de jubilación
    3. Cálculo de porcentaje según años cotizados
    4. Aplicación de coeficientes reductores o incrementos
    5. Aplicación de topes máximo y mínimo
    6. Cálculo de complementos a mínimos si procede
    
    **Parámetros requeridos:**
    - `fecha_nacimiento`: Fecha de nacimiento del solicitante
    - `fecha_jubilacion_deseada`: Fecha deseada de jubilación
    - `sexo`: Sexo del solicitante (M/F)
    - `carencia_generica`: Años totales cotizados
    - `carencia_especifica`: Años cotizados en últimos 15 años
    - `base_reguladora`: Base reguladora ya calculada (€)
    - `tipo_jubilacion`: Tipo de jubilación solicitada
    
    
    **Parámetros opcionales según tipo:**
    - Para jubilación parcial: `datos_parcial`
    - Para anticipada involuntaria: No requiere datos adicionales (simplificado)
    - Para demorada: `datos_demorada`
    
    **Respuesta:**
    - Validación de requisitos con errores específicos
    - Cálculo detallado de la pensión (si es válida)
    - Lista de reglas aplicadas
    - Observaciones adicionales
    """
    print(f"\n🔥 ENDPOINT EJECUTÁNDOSE - NUEVA VERSIÓN")
    print(f"   - Tipo jubilación: {solicitud.tipo_jubilacion}")
    print(f"   - Años cotizados: {solicitud.carencia_generica / 365:.2f}")
    print(f"   - Fecha jubilación: {solicitud.fecha_jubilacion_deseada}")
    
    try:
        logger.info(f"Iniciando simulación para {solicitud.tipo_jubilacion.value}")
        
        # Ejecutar la simulación
        resultado = engine.simular_pension(solicitud)
        
        logger.info(f"Simulación completada. Válida: {resultado.validacion.es_valido}")
        
        return resultado
        
    except Exception as e:
        logger.error(f"Error en simulación: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error interno del servidor: {str(e)}"
        )

@app.post("/validar-requisitos", tags=["Validación"])
async def validar_solo_requisitos(
    solicitud: SolicitudPension,
    engine: PensionRulesEngine = Depends(get_pension_engine)
) -> Dict[str, Any]:
    """
    **Validar únicamente los requisitos sin calcular la pensión**
    
    Útil para verificar si un solicitante cumple los requisitos
    antes de proceder con el cálculo completo.
    
    **Retorna:**
    - Estado de validación (válido/inválido)
    - Lista detallada de errores de validación
    - Advertencias si las hay
    - Reglas que se han evaluado
    """
    try:
        logger.info(f"Validando requisitos para {solicitud.tipo_jubilacion.value}")
        
        # Solo ejecutar validación
        validacion = engine._validar_requisitos(solicitud)
        
        return {
            "validacion": validacion,
            "reglas_evaluadas": engine.reglas_aplicadas,
            "observaciones": engine.observaciones
        }
        
    except Exception as e:
        logger.error(f"Error en validación: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error interno del servidor: {str(e)}"
        )

@app.get("/tipos-jubilacion", tags=["Información"])
async def obtener_tipos_jubilacion():
    """
    **Obtener información sobre los tipos de jubilación soportados**
    
    Devuelve la lista de tipos de jubilación disponibles con sus
    características principales y requisitos básicos.
    """
    return {
        "tipos_disponibles": {
            "ordinaria": {
                "descripcion": "Jubilación a edad legal ordinaria",
                "edad_minima": "65-67 años según año y cotización",
                "cotizacion_minima": "15 años (2 en últimos 15)",
                "anticipacion_maxima": "No aplica"
            },
            "anticipada_involuntaria": {
                "descripcion": "Jubilación por cese involuntario",
                "edad_minima": "Hasta 4 años antes de edad ordinaria",
                "cotizacion_minima": "33 años efectivos",
                "requisitos_adicionales": "Causa válida de cese + 6 meses desempleo"
            },
            "anticipada_voluntaria": {
                "descripcion": "Jubilación voluntaria anticipada",
                "edad_minima": "Hasta 2 años antes de edad ordinaria", 
                "cotizacion_minima": "35 años efectivos",
                "requisitos_adicionales": "Pensión debe superar mínima ordinaria"
            },
            "parcial": {
                "descripcion": "Jubilación parcial con reducción jornada",
                "modalidades": {
                    "sin_relevo": "Solo a edad ordinaria",
                    "con_relevo": "Hasta 3 años antes + contrato relevo"
                },
                "reduccion_jornada": "25% - 75%"
            },
            "demorada": {
                "descripcion": "Jubilación retrasada con incrementos",
                "edad_minima": "Superior a edad ordinaria",
                "beneficios": "4% anual + complementos especiales"
            }
        }
    }

@app.get("/parametros-vigentes", tags=["Información"])
async def obtener_parametros_vigentes():
    """
    **Obtener los parámetros oficiales vigentes para el cálculo**
    
    Devuelve los parámetros actuales basados en la normativa oficial:
    - Edades de jubilación por año
    - Porcentajes según años cotizados
    - Coeficientes reductores
    - Topes de pensión máxima y mínima
    """
    config = config_manager.get_config()
    return {
        "año_referencia": 2025,
        "edades_jubilacion": config['edades_jubilacion'],
        "cotizacion_minima": config['cotizacion_minima'],
        "porcentajes_pension": config['porcentajes_pension'],
        "topes_pension_2025": config['topes_pension_2025'],
        "fuente": "LGSS, Ley 21/2021, RD 35/2025"
    }

@app.get("/reglas-sistema", tags=["Información"])
async def obtener_reglas_sistema():
    """
    **Obtener descripción de las reglas del sistema**
    
    Lista las principales reglas implementadas organizadas por categoría.
    Útil para auditores y expertos legales.
    """
    return {
        "reglas_validacion": {
            "generales": [
                "R001: Carencia genérica mínima 15 años",
                "R002: Carencia específica mínima 2 años en últimos 15"
            ],
            "ordinaria": [
                "R010-R011: Edad ordinaria según año y cotización"
            ],
            "anticipada_involuntaria": [
                "R020: Máximo 4 años anticipación",
                "R021: Mínimo 33 años cotizados",
                "R022: 6 meses inscrito desempleo",
                "R023: Causa de cese válida"
            ],
            "anticipada_voluntaria": [
                "R030: Máximo 2 años anticipación",
                "R031: Mínimo 35 años cotizados",
                "R032: Pensión debe superar mínima"
            ],
            "parcial": [
                "R040: Sin relevo a edad ordinaria",
                "R041: Con relevo hasta 3 años antes",
                "R042: Reducción jornada 25%-75%",
                "R043: Limitación primer año"
            ],
            "demorada": [
                "R050: Edad superior a ordinaria",
                "R051: Requisitos cumplidos a edad ordinaria"
            ]
        },
        "reglas_calculo": [
            "R100: Porcentaje base según años cotizados",
            "R101: Coeficientes reductores anticipación",
            "R102: Incrementos por demora",
            "R103: Topes máximo y mínimo",
            "R104: Cálculo específico parcial"
        ]
    }

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Manejador personalizado de excepciones HTTP"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "mensaje": exc.detail,
            "codigo": exc.status_code
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Manejador general de excepciones"""
    logger.error(f"Error no controlado: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "mensaje": "Error interno del servidor",
            "codigo": 500
        }
    )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 