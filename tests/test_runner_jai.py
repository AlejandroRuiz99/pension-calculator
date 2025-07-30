#!/usr/bin/env python3
"""
🧪 RUNNER DE TESTS - JUBILACIÓN ANTICIPADA INVOLUNTARIA
======================================================

Runner específico para ejecutar test cases de jubilación anticipada involuntaria.
"""

import sys
import requests
import json
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import colorama
from colorama import Fore, Style, Back

# Importar el runner base y modelos
from test_runner import (
    Config, Logger, ValidadorResultados, ClienteAPI, TestExecutor, 
    TestRunner, ResultadoEsperadoTest, TestCase, TipoResultado, 
    ResultadoTest, ResumenEjecucion
)

# Inicializar colorama para colores en terminal
colorama.init(autoreset=True)

def main():
    """Función principal del runner para JAI"""
    try:
        # Importar test cases de JAI
        from test_cases_anticipada_involuntaria import test_cases_anticipada_involuntaria
        
        # Configurar runner
        runner = TestRunner()
        
        # Ejecutar suite de tests
        resumen = runner.ejecutar_suite(
            test_cases_anticipada_involuntaria, 
            "JUBILACIÓN ANTICIPADA INVOLUNTARIA"
        )
        
        # Código de salida basado en resultados
        if resumen.fallidos > 0 or resumen.errores > 0:
            sys.exit(1)
        else:
            sys.exit(0)
            
    except ImportError as e:
        Logger.error(f"Error importando test cases: {e}")
        Logger.error("Asegúrate de que el archivo test_cases_anticipada_involuntaria.py existe en la carpeta tests")
        sys.exit(1)
    except Exception as e:
        Logger.error(f"Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 