#!/usr/bin/env python3
"""
📋 TEST CASES - JUBILACIÓN ANTICIPADA INVOLUNTARIA
================================================

Casos de prueba específicos para validar cálculos de jubilación anticipada involuntaria.
"""

from test_runner import ResultadoEsperadoTest, TestCase

# ============================================================================
# TEST CASES - JUBILACIÓN ANTICIPADA INVOLUNTARIA  
# ============================================================================

test_cases_anticipada_involuntaria = [
    TestCase(
        nombre="ard_1",
        descripcion="",
        entrada={
            "fecha_nacimiento": "1960-12-21",
            "fecha_jubilacion_deseada": "2025-03-21",
            "sexo": "M",
            "carencia_generica": 13264, 
            "carencia_especifica": 5475,
            "base_reguladora": 3101,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=99.0,
            porcentaje_anticipada=83.0,
            pension_final=2587,
            observaciones="FALLA PERO EL RESULTADO DEL SIMULADOR ANTIGUO NO TIENE SENTIDO RESPECTO A LA EDAD ORDINARIA PARA ESE AÑO Y COEF REDUCTORES",
            espera_error=False
        ),
    ),
    TestCase(
        nombre="ard_2",
        descripcion="",
        entrada={
            "fecha_nacimiento": "1960-12-21",
            "fecha_jubilacion_deseada": "2025-12-21",
            "sexo": "M",
            "carencia_generica": 13539, 
            "carencia_especifica": 5475,
            "base_reguladora": 3148,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=92.0,
            pension_final=2896,
            observaciones="",
            espera_error=False
        ),
    ),
    TestCase(
        nombre="ard_3",
        descripcion="",
        entrada={
            "fecha_nacimiento": "1960-12-21",
            "fecha_jubilacion_deseada": "2026-06-21",
            "sexo": "M",
            "carencia_generica": 13721, 
            "carencia_especifica": 5475,
            "base_reguladora": 3169,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=94.0,
            pension_final=3005.38,
            observaciones="",
            espera_error=False
        ),
    ),
    TestCase(
        nombre="atf_1",
        descripcion="",
        entrada={
            "fecha_nacimiento": "1962-02-14",
            "fecha_jubilacion_deseada": "2025-08-14",
            "sexo": "M",
            "carencia_generica": 13588, 
            "carencia_especifica": 5475,
            "base_reguladora": 3609,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=91.0,
            pension_final=3169.38,
            observaciones="DEBERIA LIMITARSE AL MAXIMO DE ESE AÑO",
            espera_error=False
        ),
    ),
    TestCase(
        nombre="atf_2",
        descripcion="",
        entrada={
            "fecha_nacimiento": "1962-02-14",
            "fecha_jubilacion_deseada": "2026-02-14",
            "sexo": "M",
            "carencia_generica": 13742, 
            "carencia_especifica": 5475,
            "base_reguladora": 3654,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=94.0,
            pension_final=3269.38,
            observaciones="DEBERIA LIMITARSE AL MAXIMO DE ESE AÑO",
            espera_error=False
        ),
    ),
    TestCase(
        nombre="atf_3",
        descripcion="",
        entrada={
            "fecha_nacimiento": "1962-02-14",
            "fecha_jubilacion_deseada": "2026-08-14",
            "sexo": "M",
            "carencia_generica": 13923, 
            "carencia_especifica": 5475,
            "base_reguladora": 3756,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=96.0,
            pension_final=3303.38,
            observaciones="DEBERIA LIMITARSE AL MAXIMO DE ESE AÑO",
            espera_error=False
        ),
    ),
] 