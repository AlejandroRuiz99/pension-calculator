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
import os

from models.pension_models import SolicitudPension, RespuestaSimulacion
from engine.pension_rules import PensionRulesEngine
from config.config_manager import config_manager

print("📦 Módulos importados correctamente")

# Configuración de entorno
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
PORT = int(os.getenv("PORT", 8000))

# Configurar logging según entorno
log_level = logging.DEBUG if DEBUG else logging.INFO
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

logger.info(f"Iniciando en modo: {ENVIRONMENT}")
logger.info(f"Debug habilitado: {DEBUG}")
logger.info(f"Puerto: {PORT}")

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

# Configurar CORS según entorno
if ENVIRONMENT == "production":
    # En producción, especificar dominios concretos
    allowed_origins = [
        "https://tu-dominio.com",
        "https://www.tu-dominio.com", 
        "https://tu-app.herokuapp.com"
    ]
else:
    # En desarrollo, permitir todos los orígenes
    allowed_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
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
    """
    **Verificación de salud del servicio**
    
    Endpoint para verificar que la API está funcionando correctamente.
    Útil para sistemas de monitoreo y balanceadores de carga.
    
    **Respuesta:**
    - `status`: Estado del servicio (healthy/unhealthy)
    - `service`: Nombre del servicio
    - `timestamp`: Marca de tiempo de la respuesta
    """
    from datetime import datetime
    return {
        "status": "healthy", 
        "service": "pension-calculator",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/info/tipos-jubilacion", tags=["Información"])
async def obtener_tipos_jubilacion():
    """
    **Obtener tipos de jubilación disponibles**
    
    Devuelve la lista completa de tipos de jubilación soportados
    por el sistema con sus características principales.
    
    **Respuesta:**
    - Lista de tipos de jubilación con descripción y requisitos básicos
    """
    return {
        "tipos_jubilacion": [
            {
                "tipo": "ordinaria",
                "nombre": "Jubilación Ordinaria",
                "descripcion": "Jubilación a la edad legal reglamentaria",
                "edad_minima": "65-67 años (según año y cotización)",
                "requisitos": ["15 años cotizados", "2 años en últimos 15"]
            },
            {
                "tipo": "anticipada_involuntaria", 
                "nombre": "Jubilación Anticipada Involuntaria",
                "descripcion": "Por cese involuntario en el trabajo",
                "edad_minima": "61 años (hasta 4 años antes)",
                "requisitos": ["33 años cotizados", "6 años en últimos 15", "Cese involuntario"]
            },
            {
                "tipo": "anticipada_voluntaria",
                "nombre": "Jubilación Anticipada Voluntaria", 
                "descripcion": "Por decisión voluntaria del trabajador",
                "edad_minima": "63 años (hasta 2 años antes)",
                "requisitos": ["35 años cotizados", "Pensión > mínima ordinaria"]
            },
            {
                "tipo": "parcial",
                "nombre": "Jubilación Parcial",
                "descripcion": "Compatibiliza pensión con trabajo a tiempo parcial",
                "edad_minima": "62 años (con relevo)",
                "requisitos": ["33 años cotizados", "6 años en empresa", "Reducción 25-75%"]
            },
            {
                "tipo": "demorada",
                "nombre": "Jubilación Demorada",
                "descripcion": "Posterior a la edad ordinaria con incrementos",
                "edad_minima": "Posterior a edad ordinaria",
                "requisitos": ["Requisitos cumplidos en edad ordinaria", "Incremento 4% anual"]
            }
        ]
    }

@app.get("/info/requisitos/{tipo_jubilacion}", tags=["Información"])
async def obtener_requisitos_tipo(tipo_jubilacion: str):
    """
    **Obtener requisitos específicos por tipo de jubilación**
    
    Devuelve los requisitos detallados para un tipo específico de jubilación.
    
    **Parámetros:**
    - `tipo_jubilacion`: Tipo de jubilación (ordinaria, anticipada_voluntaria, etc.)
    
    **Respuesta:**
    - Requisitos específicos del tipo de jubilación solicitado
    """
    requisitos_por_tipo = {
        "ordinaria": {
            "carencia_generica": "15 años mínimo",
            "carencia_especifica": "2 años en últimos 15",
            "edad": "65-67 años según año y cotización",
            "observaciones": "Edad reglamentaria variable según transición 2013-2027"
        },
        "anticipada_involuntaria": {
            "carencia_generica": "33 años mínimo", 
            "carencia_especifica": "6 años en últimos 15",
            "edad": "61 años mínimo (máximo 4 años antes)",
            "cese_involuntario": "Requerido",
            "observaciones": "Coeficientes reductores más favorables"
        },
        "anticipada_voluntaria": {
            "carencia_generica": "35 años mínimo",
            "carencia_especifica": "2 años en últimos 15", 
            "edad": "63 años mínimo (máximo 2 años antes)",
            "pension_minima": "Debe superar mínima ordinaria",
            "observaciones": "Coeficientes reductores menos favorables"
        },
        "parcial": {
            "carencia_generica": "33 años mínimo",
            "carencia_especifica": "2 años en últimos 15",
            "edad": "62 años con relevo, ordinaria sin relevo",
            "antiguedad_empresa": "6 años mínimo",
            "reduccion_jornada": "25%-75%",
            "observaciones": "Requiere contrato de relevo para anticipación"
        },
        "demorada": {
            "carencia_generica": "Requisitos cumplidos en edad ordinaria",
            "carencia_especifica": "2 años en últimos 15",
            "edad": "Superior a edad ordinaria",
            "observaciones": "Incremento 4% anual, opción tanto alzado"
        }
    }
    
    if tipo_jubilacion not in requisitos_por_tipo:
        raise HTTPException(
            status_code=404,
            detail=f"Tipo de jubilación '{tipo_jubilacion}' no encontrado"
        )
    
    return {
        "tipo": tipo_jubilacion,
        "requisitos": requisitos_por_tipo[tipo_jubilacion]
    }

@app.post(
    "/simular-pension", 
    response_model=RespuestaSimulacion, 
    tags=["Simulación"],
    summary="Simular cálculo de pensión de jubilación",
    responses={
        200: {
            "description": "Simulación completada exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "validacion": {
                            "es_valido": True,
                            "errores": [],
                            "advertencias": []
                        },
                        "calculo": {
                            "porcentaje_anos_cotizados": 100.0,
                            "porcentaje_anticipacion_demora": 88.0,
                            "pension_antes_topes": 1631.41,
                            "pension_minima_aplicable": 868.07,
                            "pension_maxima_aplicable": 3467.60,
                            "complemento_minimos": 0,
                            "pension_final": 1631.41
                        },
                        "edad_jubilacion_anos": 63.04,
                        "anos_cotizados": 49.1,
                        "reglas_aplicadas": [
                            "R001: Carencia genérica válida (49.1 años ≥ 15 años)",
                            "R100: 49.1 años = 100.00%",
                            "R101: Coeficientes reductores voluntaria: 24 meses = -12.00%"
                        ],
                        "observaciones": ["Todos los requisitos se cumplen correctamente"],
                        "fecha_calculo": "2025-08-26",
                        "version_sistema": "1.0.0"
                    }
                }
            }
        },
        400: {
            "description": "Error de validación en los datos de entrada",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Validation error: campo requerido"
                    }
                }
            }
        },
        500: {
            "description": "Error interno del servidor"
        }
    }
)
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
    # Configuración según entorno
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=DEBUG,
        log_level="debug" if DEBUG else "info",
        access_log=DEBUG
    ) 