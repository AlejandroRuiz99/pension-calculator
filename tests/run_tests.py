#!/usr/bin/env python3
"""
🚀 SCRIPT DE EJECUCIÓN DE TESTS
==============================

Script helper para ejecutar diferentes suites de tests con opciones configurables.
"""

import sys
import argparse
from test_runner import TestRunner, Config, Logger


def configurar_argumentos():
    """Configura los argumentos de línea de comandos"""
    parser = argparse.ArgumentParser(
        description="🧪 Runner de Tests para Simulador de Pensiones",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python run_tests.py                          # Ejecutar todos los tests JAV
  python run_tests.py --verbose                # Mostrar detalles de tests exitosos
  python run_tests.py --debug                  # Mostrar requests JSON
  python run_tests.py --tolerancia-pension 500 # Tolerancia de ±500€
  python run_tests.py --tolerancia-porcentaje 5 # Tolerancia de ±5%
  python run_tests.py --url http://api.local:8080 # API personalizada
        """
    )
    
    parser.add_argument(
        "--suite", 
        choices=["jav", "jai", "ordinaria", "demorada", "parcial"],
        default="jav",
        help="Suite de tests a ejecutar (default: jav)"
    )
    
    parser.add_argument(
        "--tolerancia-pension",
        type=float,
        default=Config.TOLERANCIA_PENSION_EUROS,
        help=f"Tolerancia para pensión final en euros (default: {Config.TOLERANCIA_PENSION_EUROS})"
    )
    
    parser.add_argument(
        "--tolerancia-porcentaje",
        type=float,
        default=Config.TOLERANCIA_PORCENTAJE,
        help=f"Tolerancia para porcentajes (default: {Config.TOLERANCIA_PORCENTAJE}%%)"
    )
    
    parser.add_argument(
        "--url",
        default=Config.API_BASE_URL,
        help=f"URL base de la API (default: {Config.API_BASE_URL})"
    )
    
    parser.add_argument(
        "--timeout",
        type=int,
        default=Config.TIMEOUT_SECONDS,
        help=f"Timeout en segundos (default: {Config.TIMEOUT_SECONDS})"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Mostrar detalles de tests exitosos"
    )
    
    parser.add_argument(
        "--debug", "-d",
        action="store_true",
        help="Mostrar requests JSON enviados a la API"
    )
    
    parser.add_argument(
        "--solo-errores",
        action="store_true",
        help="Mostrar solo tests que fallan"
    )
    
    parser.add_argument(
        "--filtro",
        type=str,
        help="Ejecutar solo tests que contengan este texto en el nombre"
    )
    
    return parser


def cargar_test_cases(suite_name: str):
    """Carga los test cases de la suite especificada"""
    try:
        if suite_name == "jav":
            from test_cases_anticipada_voluntaria import test_cases_anticipada_voluntaria
            return test_cases_anticipada_voluntaria, "JUBILACIÓN ANTICIPADA VOLUNTARIA"
        
        elif suite_name == "jai":
            # Placeholder para cuando se implementen
            Logger.error("Suite JAI aún no implementada")
            return [], "JUBILACIÓN ANTICIPADA INVOLUNTARIA"
        
        elif suite_name == "ordinaria":
            # Placeholder para cuando se implementen
            Logger.error("Suite Ordinaria aún no implementada")
            return [], "JUBILACIÓN ORDINARIA"
        
        elif suite_name == "demorada":
            # Placeholder para cuando se implementen
            Logger.error("Suite Demorada aún no implementada")
            return [], "JUBILACIÓN DEMORADA"
        
        elif suite_name == "parcial":
            # Placeholder para cuando se implementen
            Logger.error("Suite Parcial aún no implementada")
            return [], "JUBILACIÓN PARCIAL"
        
        else:
            Logger.error(f"Suite desconocida: {suite_name}")
            return [], "DESCONOCIDA"
            
    except ImportError as e:
        Logger.error(f"Error importando test cases de {suite_name}: {e}")
        return [], suite_name.upper()


def aplicar_filtro(test_cases, filtro: str):
    """Aplica filtro de nombre a los test cases"""
    if not filtro:
        return test_cases
    
    filtrados = [tc for tc in test_cases if filtro.lower() in tc.nombre.lower()]
    Logger.info(f"Filtro '{filtro}' aplicado: {len(filtrados)}/{len(test_cases)} tests")
    return filtrados


def mostrar_info_configuracion(args):
    """Muestra la configuración actual"""
    Logger.subtitulo("⚙️ CONFIGURACIÓN")
    Logger.info(f"Suite: {args.suite.upper()}")
    Logger.info(f"API URL: {args.url}")
    Logger.info(f"Timeout: {args.timeout}s")
    Logger.info(f"Tolerancia pensión: ±{args.tolerancia_pension}€")
    Logger.info(f"Tolerancia porcentaje: ±{args.tolerancia_porcentaje}%")
    
    if args.verbose:
        Logger.info("Modo verbose: SÍ")
    if args.debug:
        Logger.info("Modo debug: SÍ")
    if args.solo_errores:
        Logger.info("Solo errores: SÍ")
    if args.filtro:
        Logger.info(f"Filtro: '{args.filtro}'")


def main():
    """Función principal"""
    parser = configurar_argumentos()
    args = parser.parse_args()
    
    # Configurar el test runner
    Config.API_BASE_URL = args.url
    Config.TIMEOUT_SECONDS = args.timeout
    Config.TOLERANCIA_PENSION_EUROS = args.tolerancia_pension
    Config.TOLERANCIA_PORCENTAJE = args.tolerancia_porcentaje
    Config.MOSTRAR_DETALLES_EXITOSOS = args.verbose
    Config.MOSTRAR_JSON_REQUESTS = args.debug
    Config.MOSTRAR_SOLO_ERRORES = args.solo_errores
    
    # Mostrar configuración
    mostrar_info_configuracion(args)
    
    # Cargar test cases
    test_cases, nombre_suite = cargar_test_cases(args.suite)
    
    if not test_cases:
        Logger.error("No se encontraron test cases para ejecutar")
        sys.exit(1)
    
    # Aplicar filtro si se especificó
    test_cases = aplicar_filtro(test_cases, args.filtro)
    
    if not test_cases:
        Logger.error("No quedan test cases después de aplicar el filtro")
        sys.exit(1)
    
    # Ejecutar tests
    runner = TestRunner()
    resumen = runner.ejecutar_suite(test_cases, nombre_suite)
    
    # Código de salida
    if resumen.fallidos > 0 or resumen.errores > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main() 