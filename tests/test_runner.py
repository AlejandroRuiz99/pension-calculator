#!/usr/bin/env python3
"""
🧪 RUNNER DE TESTS - SIMULADOR DE PENSIONES
==========================================

Runner robusto y elegante para ejecutar test cases del simulador de pensiones.
Valida resultados con tolerancias configurables y manejo de errores exhaustivo.
"""

import sys
import argparse
import os
import requests
import json
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import colorama
from colorama import Fore, Style, Back

# Inicializar colorama para colores en terminal
colorama.init(autoreset=True)

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

class Config:
    """Configuración del test runner"""
    API_BASE_URL = "http://localhost:8000"
    TIMEOUT_SECONDS = 30
    
    # Tolerancias para validación de resultados
    TOLERANCIA_PENSION_EUROS = 300.0  # ±300€ en pensión final
    TOLERANCIA_PORCENTAJE = 7.0       # ±7% en porcentaje aplicado
    
    # Configuración de output
    MOSTRAR_DETALLES_EXITOSOS = False
    MOSTRAR_JSON_REQUESTS = False
    MOSTRAR_SOLO_ERRORES = False


# ============================================================================
# MODELOS DE DATOS PARA TESTING
# ============================================================================

@dataclass
class ResultadoEsperadoTest:
    """Resultado esperado para un test case"""
    porcentaje_aplicado: float
    pension_final: float
    porcentaje_anticipada: float = 100.0
    observaciones: str = ""
    espera_error: bool = False


@dataclass 
class TestCase:
    """Caso de prueba para testing"""
    nombre: str
    descripcion: str
    entrada: Dict[str, Any]
    esperado: ResultadoEsperadoTest
    activo: bool = True


class TipoResultado(Enum):
    """Tipos de resultado de test"""
    EXITO = "✅ ÉXITO"
    FALLO = "❌ FALLO"
    ERROR_API = "🔥 ERROR API"
    ERROR_CONEXION = "🌐 ERROR CONEXIÓN"
    ERROR_VALIDACION = "⚠️ ERROR VALIDACIÓN"


@dataclass
class ResultadoTest:
    """Resultado de ejecución de un test case"""
    nombre: str
    tipo: TipoResultado
    mensaje: str
    detalles: Dict[str, Any]
    tiempo_ejecucion: float
    esperaba_error: bool
    obtuvo_error: bool


@dataclass
class ResumenEjecucion:
    """Resumen completo de la ejecución de tests"""
    total_tests: int
    exitosos: int
    fallidos: int
    errores: int
    tiempo_total: float
    resultados: List[ResultadoTest]


# ============================================================================
# UTILIDADES
# ============================================================================

class Logger:
    """Sistema de logging con colores para terminal"""
    
    @staticmethod
    def titulo(texto: str):
        """Imprime título principal"""
        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'='*60}")
        print(f"{texto.center(60)}")
        print(f"{'='*60}{Style.RESET_ALL}")
    
    @staticmethod
    def subtitulo(texto: str):
        """Imprime subtítulo"""
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}{'-'*50}")
        print(f"{texto}")
        print(f"{'-'*50}{Style.RESET_ALL}")
    
    @staticmethod
    def exito(texto: str):
        """Mensaje de éxito"""
        print(f"{Fore.GREEN}{Style.BRIGHT}{texto}{Style.RESET_ALL}")
    
    @staticmethod
    def error(texto: str):
        """Mensaje de error"""
        print(f"{Fore.RED}{Style.BRIGHT}{texto}{Style.RESET_ALL}")
    
    @staticmethod
    def advertencia(texto: str):
        """Mensaje de advertencia"""
        print(f"{Fore.YELLOW}{texto}{Style.RESET_ALL}")
    
    @staticmethod
    def info(texto: str):
        """Mensaje informativo"""
        print(f"{Fore.CYAN}{texto}{Style.RESET_ALL}")
    
    @staticmethod
    def detalle(texto: str):
        """Mensaje de detalle"""
        print(f"{Fore.WHITE}{Style.DIM}  → {texto}{Style.RESET_ALL}")


class ValidadorResultados:
    """Validador de resultados con tolerancias configurables"""
    
    @staticmethod
    def validar_pension(esperada: float, obtenida: float, tolerancia: float = Config.TOLERANCIA_PENSION_EUROS) -> Tuple[bool, str]:
        """Valida pensión final con tolerancia en euros"""
        diferencia = abs(esperada - obtenida)
        es_valido = diferencia <= tolerancia
        
        mensaje = f"Pensión: esperada={esperada:.2f}€, obtenida={obtenida:.2f}€, diferencia={diferencia:.2f}€"
        if not es_valido:
            mensaje += f" (SUPERA tolerancia de ±{tolerancia}€)"
        
        return es_valido, mensaje
    
    @staticmethod
    def validar_porcentaje(esperado: float, obtenido: float, tolerancia: float = Config.TOLERANCIA_PORCENTAJE) -> Tuple[bool, str]:
        """Valida porcentaje con tolerancia porcentual"""
        diferencia = abs(esperado - obtenido)
        es_valido = diferencia <= tolerancia
        
        mensaje = f"Porcentaje: esperado={esperado:.2f}%, obtenido={obtenido:.2f}%, diferencia={diferencia:.2f}%"
        if not es_valido:
            mensaje += f" (SUPERA tolerancia de ±{tolerancia}%)"
        
        return es_valido, mensaje
    
    @staticmethod
    def validar_error_esperado(esperaba_error: bool, obtuvo_error: bool, validacion_api: Dict) -> Tuple[bool, str]:
        """Valida si se obtuvo el error esperado"""
        if esperaba_error and not obtuvo_error:
            return False, "Se esperaba error pero la validación fue exitosa"
        
        if not esperaba_error and obtuvo_error:
            errores = validacion_api.get("errores", [])
            mensaje_error = errores[0].get("mensaje", "Error desconocido") if errores else "Error sin mensaje"
            return False, f"No se esperaba error pero falló: {mensaje_error}"
        
        if esperaba_error and obtuvo_error:
            return True, "Error esperado obtenido correctamente"
        
        return True, "Validación exitosa según lo esperado"


# ============================================================================
# CLIENTE API
# ============================================================================

class ClienteAPI:
    """Cliente para comunicarse con la API de simulación de pensiones"""
    
    def __init__(self, base_url: str = Config.API_BASE_URL):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'PensionTestRunner/1.0'
        })
    
    def simular_pension(self, datos_entrada: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], str]:
        """
        Envía solicitud de simulación a la API
        
        Returns:
            Tuple[success, response_data, error_message]
        """
        try:
            # Convertir entrada a formato de API
            payload = self._convertir_entrada_a_payload(datos_entrada)
            
            if Config.MOSTRAR_JSON_REQUESTS:
                Logger.detalle(f"Payload enviado: {json.dumps(payload, indent=2, ensure_ascii=False)}")
            
            # Realizar solicitud
            response = self.session.post(
                f"{self.base_url}/simular-pension",
                json=payload,
                timeout=Config.TIMEOUT_SECONDS
            )
            
            # Procesar respuesta
            if response.status_code == 200:
                data = response.json()
                return True, data, ""
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get("detail", f"HTTP {response.status_code}")
                except:
                    error_msg = f"HTTP {response.status_code}: {response.text[:200]}"
                
                return False, {}, error_msg
                
        except requests.exceptions.Timeout:
            return False, {}, f"Timeout después de {Config.TIMEOUT_SECONDS}s"
        except requests.exceptions.ConnectionError:
            return False, {}, "No se puede conectar con la API"
        except Exception as e:
            return False, {}, f"Error inesperado: {str(e)}"
    
    def _convertir_entrada_a_payload(self, entrada: Dict[str, Any]) -> Dict[str, Any]:
        """Convierte datos de entrada del test case al formato esperado por la API"""
        payload = {
            "fecha_nacimiento": entrada["fecha_nacimiento"],
            "fecha_jubilacion_deseada": entrada["fecha_jubilacion_deseada"],
            "sexo": entrada["sexo"],
            "carencia_generica": entrada["carencia_generica"],
            "carencia_especifica": entrada["carencia_especifica"],
            "base_reguladora": str(entrada["base_reguladora"]),
            "tipo_jubilacion": entrada["tipo_jubilacion"],
            "otras_rentas_anuales": str(entrada.get("otras_rentas_anuales", 0))
        }
        
        # Agregar datos específicos si existen
        for campo_datos in ["datos_anticipada_voluntaria", "datos_anticipada_involuntaria", 
                           "datos_parcial", "datos_demorada"]:
            if campo_datos in entrada and entrada[campo_datos]:
                payload[campo_datos] = entrada[campo_datos]
        
        return payload


# ============================================================================
# EXECUTOR DE TESTS
# ============================================================================

class TestExecutor:
    """Ejecutor principal de test cases"""
    
    def __init__(self):
        self.cliente_api = ClienteAPI()
        self.validador = ValidadorResultados()
    
    def ejecutar_test_case(self, test_case) -> ResultadoTest:
        """Ejecuta un test case individual"""
        inicio = datetime.now()
        
        try:
            # Realizar llamada a la API
            exito_api, respuesta, error_msg = self.cliente_api.simular_pension(test_case.entrada)
            
            tiempo_ejecucion = (datetime.now() - inicio).total_seconds()
            
            # Si hubo error de conexión/API
            if not exito_api:
                return ResultadoTest(
                    nombre=test_case.nombre,
                    tipo=TipoResultado.ERROR_CONEXION,
                    mensaje=f"Error de API: {error_msg}",
                    detalles={"error": error_msg},
                    tiempo_ejecucion=tiempo_ejecucion,
                    esperaba_error=test_case.esperado.espera_error,
                    obtuvo_error=True
                )
            
            # Validar respuesta
            return self._validar_respuesta(test_case, respuesta, tiempo_ejecucion)
            
        except Exception as e:
            tiempo_ejecucion = (datetime.now() - inicio).total_seconds()
            return ResultadoTest(
                nombre=test_case.nombre,
                tipo=TipoResultado.ERROR_VALIDACION,
                mensaje=f"Error durante ejecución: {str(e)}",
                detalles={"excepcion": str(e)},
                tiempo_ejecucion=tiempo_ejecucion,
                esperaba_error=test_case.esperado.espera_error,
                obtuvo_error=True
            )
    
    def _validar_respuesta(self, test_case, respuesta: Dict, tiempo_ejecucion: float) -> ResultadoTest:
        """Valida la respuesta de la API contra los resultados esperados"""
        validacion = respuesta.get("validacion", {})
        es_valido = validacion.get("es_valido", False)
        calculo = respuesta.get("calculo")
        
        # Determinar si hubo error
        obtuvo_error = not es_valido
        esperaba_error = test_case.esperado.espera_error
        
        # Validar expectativa de error
        error_valido, mensaje_error = self.validador.validar_error_esperado(
            esperaba_error, obtuvo_error, validacion
        )
        
        if not error_valido:
            return ResultadoTest(
                nombre=test_case.nombre,
                tipo=TipoResultado.FALLO,
                mensaje=mensaje_error,
                detalles={
                    "esperaba_error": esperaba_error,
                    "obtuvo_error": obtuvo_error,
                    "validacion_api": validacion
                },
                tiempo_ejecucion=tiempo_ejecucion,
                esperaba_error=esperaba_error,
                obtuvo_error=obtuvo_error
            )
        
        # Si se esperaba error y se obtuvo, es éxito
        if esperaba_error and obtuvo_error:
            return ResultadoTest(
                nombre=test_case.nombre,
                tipo=TipoResultado.EXITO,
                mensaje="Error esperado obtenido correctamente",
                detalles={
                    "errores_api": validacion.get("errores", []),
                    "mensaje_esperado": test_case.esperado.observaciones
                },
                tiempo_ejecucion=tiempo_ejecucion,
                esperaba_error=esperaba_error,
                obtuvo_error=obtuvo_error
            )
        
        # Si no se esperaba error y no hubo error, validar resultados numéricos
        if not esperaba_error and not obtuvo_error and calculo:
            return self._validar_resultados_numericos(test_case, calculo, tiempo_ejecucion)
        
        # Caso no contemplado
        return ResultadoTest(
            nombre=test_case.nombre,
            tipo=TipoResultado.ERROR_VALIDACION,
            mensaje="Estado de validación no contemplado",
            detalles={
                "esperaba_error": esperaba_error,
                "obtuvo_error": obtuvo_error,
                "tiene_calculo": calculo is not None
            },
            tiempo_ejecucion=tiempo_ejecucion,
            esperaba_error=esperaba_error,
            obtuvo_error=obtuvo_error
        )
    
    def _validar_resultados_numericos(self, test_case, calculo: Dict, tiempo_ejecucion: float) -> ResultadoTest:
        """Valida los resultados numéricos contra los esperados"""
        errores_validacion = []
        
        # Extraer valores obtenidos
        pension_final_obtenida = float(calculo.get("pension_final", 0))
        porcentaje_obtenido = float(calculo.get("porcentaje_anos_cotizados", 0))
        porcentaje_anticipada_obtenido = float(calculo.get("porcentaje_anticipacion_demora", 100))
        
        # Validar pensión final
        pension_valida, msg_pension = self.validador.validar_pension(
            test_case.esperado.pension_final, pension_final_obtenida
        )
        if not pension_valida:
            errores_validacion.append(msg_pension)
        
        # Validar porcentaje aplicado
        porcentaje_valido, msg_porcentaje = self.validador.validar_porcentaje(
            test_case.esperado.porcentaje_aplicado, porcentaje_obtenido
        )
        if not porcentaje_valido:
            errores_validacion.append(msg_porcentaje)
        
        # Crear resultado
        if errores_validacion:
            return ResultadoTest(
                nombre=test_case.nombre,
                tipo=TipoResultado.FALLO,
                mensaje=f"Fallos de validación: {len(errores_validacion)}",
                detalles={
                    "errores": errores_validacion,
                    "valores_obtenidos": {
                        "pension_final": pension_final_obtenida,
                        "porcentaje_aplicado": porcentaje_obtenido,
                        "porcentaje_anticipada": porcentaje_anticipada_obtenido
                    },
                    "valores_esperados": {
                        "pension_final": test_case.esperado.pension_final,
                        "porcentaje_aplicado": test_case.esperado.porcentaje_aplicado,
                        "porcentaje_anticipada": test_case.esperado.porcentaje_anticipada
                    }
                },
                tiempo_ejecucion=tiempo_ejecucion,
                esperaba_error=False,
                obtuvo_error=False
            )
        else:
            return ResultadoTest(
                nombre=test_case.nombre,
                tipo=TipoResultado.EXITO,
                mensaje="Todas las validaciones pasaron exitosamente",
                detalles={
                    "validaciones": [msg_pension, msg_porcentaje],
                    "valores_obtenidos": {
                        "pension_final": pension_final_obtenida,
                        "porcentaje_aplicado": porcentaje_obtenido,
                        "porcentaje_anticipada": porcentaje_anticipada_obtenido
                    }
                },
                tiempo_ejecucion=tiempo_ejecucion,
                esperaba_error=False,
                obtuvo_error=False
            )


# ============================================================================
# RUNNER PRINCIPAL
# ============================================================================

class TestRunner:
    """Runner principal que coordina la ejecución de todos los tests"""
    
    def __init__(self):
        self.executor = TestExecutor()
    
    def ejecutar_suite(self, test_cases: List, nombre_suite: str = "Test Suite") -> ResumenEjecucion:
        """Ejecuta una suite completa de test cases"""
        Logger.titulo(f"🧪 EJECUTANDO {nombre_suite.upper()}")
        Logger.info(f"Total de test cases: {len(test_cases)}")
        
        inicio_suite = datetime.now()
        resultados = []
        
        for i, test_case in enumerate(test_cases, 1):
            if not test_case.activo:
                Logger.advertencia(f"[{i:02d}] SALTADO: {test_case.nombre} (inactivo)")
                continue
                
            Logger.info(f"[{i:02d}] Ejecutando: {test_case.nombre}")
            
            resultado = self.executor.ejecutar_test_case(test_case)
            resultados.append(resultado)
            
            # Mostrar resultado inmediato
            self._mostrar_resultado_inmediato(resultado)
        
        tiempo_total = (datetime.now() - inicio_suite).total_seconds()
        
        # Generar resumen
        resumen = self._generar_resumen(resultados, tiempo_total)
        self._mostrar_resumen_final(resumen, nombre_suite)
        
        return resumen
    
    def _mostrar_resultado_inmediato(self, resultado: ResultadoTest):
        """Muestra el resultado de un test inmediatamente"""
        if resultado.tipo == TipoResultado.EXITO:
            if Config.MOSTRAR_DETALLES_EXITOSOS:
                Logger.exito(f"    {resultado.tipo.value} ({resultado.tiempo_ejecucion:.2f}s)")
                Logger.detalle(resultado.mensaje)
            else:
                Logger.exito(f"    {resultado.tipo.value} ({resultado.tiempo_ejecucion:.2f}s)")
        else:
            if not Config.MOSTRAR_SOLO_ERRORES:
                Logger.error(f"    {resultado.tipo.value} ({resultado.tiempo_ejecucion:.2f}s)")
                Logger.error(f"    {resultado.mensaje}")
                
                # Mostrar detalles de error
                if "errores" in resultado.detalles:
                    for error in resultado.detalles["errores"]:
                        Logger.detalle(f"• {error}")
    
    def _generar_resumen(self, resultados: List[ResultadoTest], tiempo_total: float) -> ResumenEjecucion:
        """Genera resumen estadístico de la ejecución"""
        exitosos = sum(1 for r in resultados if r.tipo == TipoResultado.EXITO)
        fallidos = sum(1 for r in resultados if r.tipo == TipoResultado.FALLO)
        errores = sum(1 for r in resultados if r.tipo in [TipoResultado.ERROR_API, 
                                                          TipoResultado.ERROR_CONEXION, 
                                                          TipoResultado.ERROR_VALIDACION])
        
        return ResumenEjecucion(
            total_tests=len(resultados),
            exitosos=exitosos,
            fallidos=fallidos,
            errores=errores,
            tiempo_total=tiempo_total,
            resultados=resultados
        )
    
    def _mostrar_resumen_final(self, resumen: ResumenEjecucion, nombre_suite: str):
        """Muestra el resumen final de la ejecución"""
        Logger.subtitulo(f"📊 RESUMEN FINAL - {nombre_suite}")
        
        # Estadísticas generales
        Logger.info(f"Tests ejecutados: {resumen.total_tests}")
        Logger.exito(f"Exitosos: {resumen.exitosos}")
        if resumen.fallidos > 0:
            Logger.error(f"Fallidos: {resumen.fallidos}")
        if resumen.errores > 0:
            Logger.error(f"Errores: {resumen.errores}")
        Logger.info(f"Tiempo total: {resumen.tiempo_total:.2f}s")
        
        # Porcentaje de éxito
        if resumen.total_tests > 0:
            porcentaje_exito = (resumen.exitosos / resumen.total_tests) * 100
            color = Fore.GREEN if porcentaje_exito >= 80 else Fore.YELLOW if porcentaje_exito >= 60 else Fore.RED
            Logger.info(f"Tasa de éxito: {color}{porcentaje_exito:.1f}%{Style.RESET_ALL}")
        
        # Detalles de fallos si los hay
        fallos = [r for r in resumen.resultados if r.tipo != TipoResultado.EXITO]
        if fallos:
            Logger.subtitulo("❌ DETALLES DE FALLOS")
            for fallo in fallos:
                Logger.error(f"• {fallo.nombre}: {fallo.mensaje}")


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def _ruta_json_por_suite(suite: str) -> str:
    """Devuelve la ruta por defecto del JSON para una suite dada"""
    suites_disponibles = {
        "anticipada_voluntaria": "test_cases_anticipada_voluntaria.json",
        "anticipada_involuntaria": "test_cases_anticipada_involuntaria.json",
        "ordinaria": "test_cases_ordinaria.json",
        "demorada": "test_cases_demorada.json",
        "parcial": "test_cases_parcial.json"
    }
    
    if suite in suites_disponibles:
        return os.path.join(os.path.dirname(__file__), suites_disponibles[suite])
    return ""


def _cargar_cases_desde_json(path: str) -> list:
    """Carga casos de test desde un archivo JSON y devuelve lista de TestCase"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("cases", data) if isinstance(data, dict) else data
        casos = []
        for item in items:
            esperado = item.get("esperado", {})
            tc = TestCase(
                nombre=item.get("nombre", "sin_nombre"),
                descripcion=item.get("descripcion", ""),
                entrada=item.get("entrada", {}),
                esperado=ResultadoEsperadoTest(
                    porcentaje_aplicado=esperado.get("porcentaje_aplicado", 0.0),
                    pension_final=esperado.get("pension_final", 0.0),
                    porcentaje_anticipada=esperado.get("porcentaje_anticipada", 100.0),
                    observaciones=esperado.get("observaciones", ""),
                    espera_error=esperado.get("espera_error", False),
                ),
                activo=item.get("activo", True),
            )
            casos.append(tc)
        return casos
    except Exception as e:
        Logger.error(f"Error cargando JSON de test cases: {e}")
        return []

def main():
    """Función principal del runner unificado"""
    parser = argparse.ArgumentParser(description="Runner de tests del simulador de pensiones")
    parser.add_argument(
        "--suite",
        choices=["anticipada_voluntaria", "anticipada_involuntaria", "ordinaria", "demorada", "parcial", "todas"],
        default="anticipada_voluntaria",
        help="Selecciona la suite a ejecutar"
    )
    # Flags de compatibilidad rápida
    parser.add_argument("--anticipada_voluntaria", action="store_true", help="Alias de --suite anticipada_voluntaria")
    parser.add_argument("--anticipada_involuntaria", action="store_true", help="Alias de --suite anticipada_involuntaria")
    parser.add_argument("--ordinaria", action="store_true", help="Alias de --suite ordinaria")
    parser.add_argument("--demorada", action="store_true", help="Alias de --suite demorada")
    parser.add_argument("--parcial", action="store_true", help="Alias de --suite parcial")
    parser.add_argument("--json", action="store_true", help="Leer los test cases desde JSON (por defecto)")
    parser.add_argument("--json_path", type=str, help="Ruta a un archivo JSON específico con test cases")
    args = parser.parse_args()

    # Resolver alias
    if args.anticipada_voluntaria:
        args.suite = "anticipada_voluntaria"
    if args.anticipada_involuntaria:
        args.suite = "anticipada_involuntaria"
    if args.ordinaria:
        args.suite = "ordinaria"
    if args.demorada:
        args.suite = "demorada"
    if args.parcial:
        args.suite = "parcial"

    try:
        runner = TestRunner()

        # Forzar modo JSON por defecto
        use_json = True

        if args.suite == "anticipada_voluntaria":
            path = args.json_path or _ruta_json_por_suite("anticipada_voluntaria")
            casos = _cargar_cases_desde_json(path)
            if not casos:
                Logger.error("No hay casos JSON cargados. ¿Ruta correcta?")
                sys.exit(1)
            resumen = runner.ejecutar_suite(casos, "JUBILACIÓN ANTICIPADA VOLUNTARIA (JSON)")
            exit_code = 1 if (resumen.fallidos > 0 or resumen.errores > 0) else 0
            sys.exit(exit_code)

        elif args.suite == "anticipada_involuntaria":
            path = args.json_path or _ruta_json_por_suite("anticipada_involuntaria")
            casos = _cargar_cases_desde_json(path)
            if not casos:
                Logger.error("No hay casos JSON cargados. ¿Ruta correcta?")
                sys.exit(1)
            resumen = runner.ejecutar_suite(casos, "JUBILACIÓN ANTICIPADA INVOLUNTARIA (JSON)")
            exit_code = 1 if (resumen.fallidos > 0 or resumen.errores > 0) else 0
            sys.exit(exit_code)

        elif args.suite == "ordinaria":
            path = args.json_path or _ruta_json_por_suite("ordinaria")
            casos = _cargar_cases_desde_json(path)
            if not casos:
                Logger.error("No hay casos JSON cargados. ¿Ruta correcta?")
                sys.exit(1)
            resumen = runner.ejecutar_suite(casos, "JUBILACIÓN ORDINARIA (JSON)")
            exit_code = 1 if (resumen.fallidos > 0 or resumen.errores > 0) else 0
            sys.exit(exit_code)

        elif args.suite == "demorada":
            path = args.json_path or _ruta_json_por_suite("demorada")
            casos = _cargar_cases_desde_json(path)
            if not casos:
                Logger.error("No hay casos JSON cargados. ¿Ruta correcta?")
                sys.exit(1)
            resumen = runner.ejecutar_suite(casos, "JUBILACIÓN DEMORADA (JSON)")
            exit_code = 1 if (resumen.fallidos > 0 or resumen.errores > 0) else 0
            sys.exit(exit_code)

        elif args.suite == "parcial":
            path = args.json_path or _ruta_json_por_suite("parcial")
            casos = _cargar_cases_desde_json(path)
            if not casos:
                Logger.error("No hay casos JSON cargados. ¿Ruta correcta?")
                sys.exit(1)
            resumen = runner.ejecutar_suite(casos, "JUBILACIÓN PARCIAL (JSON)")
            exit_code = 1 if (resumen.fallidos > 0 or resumen.errores > 0) else 0
            sys.exit(exit_code)

        elif args.suite == "todas":
            exit_code_total = 0
            suites_todas = [
                ("anticipada_voluntaria", "JUBILACIÓN ANTICIPADA VOLUNTARIA"),
                ("anticipada_involuntaria", "JUBILACIÓN ANTICIPADA INVOLUNTARIA"),
                ("ordinaria", "JUBILACIÓN ORDINARIA"),
                ("demorada", "JUBILACIÓN DEMORADA"),
                ("parcial", "JUBILACIÓN PARCIAL")
            ]
            
            for suite_nombre, suite_titulo in suites_todas:
                path = _ruta_json_por_suite(suite_nombre)
                casos = _cargar_cases_desde_json(path)
                if not casos:
                    Logger.error(f"No hay casos JSON para {suite_titulo}. ¿Archivo {path} existe?")
                    exit_code_total = 1
                    continue
                
                resumen = runner.ejecutar_suite(casos, f"{suite_titulo} (JSON)")
                if resumen.fallidos > 0 or resumen.errores > 0:
                    exit_code_total = 1

            sys.exit(exit_code_total)

    except ImportError as e:
        Logger.error(f"Error importando test cases: {e}")
        Logger.error("Asegúrate de que los archivos de test existen en la carpeta tests")
        sys.exit(1)
    except Exception as e:
        Logger.error(f"Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 