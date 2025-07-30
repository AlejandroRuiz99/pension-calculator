#!/usr/bin/env python3
"""
📋 BATERÍA DE PRUEBAS - CLASES BASE
==================================

Clases base y estructura para las baterías de pruebas del sistema de pensiones.
Este archivo ahora importa los modelos centralizados del test_runner.
"""

# Importar modelos centralizados del test_runner
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'tests'))

from test_runner import ResultadoEsperadoTest, TestCase

# Mantener alias para compatibilidad con código existente
ResultadoEsperado = ResultadoEsperadoTest 