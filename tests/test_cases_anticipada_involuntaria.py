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
        nombre="JAI_001_ERROR_Anticipacion_5_5_Años_v3",
        descripcion="CASO ERROR: Anticipación excesiva 5.5 años (debe fallar por >4 años)",
        entrada={
            "fecha_nacimiento": "1963-03-15",
            "fecha_jubilacion_deseada": "2024-03-15",  # 61 años (5.5 años antes ordinaria)
            "sexo": "M",
            "carencia_generica": 12775,  # 35 años cotizados
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2800.50,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (5.5 años > 4 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_002_ERROR_Carencia_Insuficiente_30_Años",
        descripcion="CASO ERROR: Carencia insuficiente 30 años (debe fallar por <33 años)",
        entrada={
            "fecha_nacimiento": "1962-07-20",
            "fecha_jubilacion_deseada": "2025-07-20",
            "sexo": "F",
            "carencia_generica": 10950,  # 30 años (insuficiente)
            "carencia_especifica": 4380,  # 12 años
            "base_reguladora": 2200.30,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por carencia insuficiente (30 años < 33 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_003_ERROR_Carencia_Especifica_Insuficiente",
        descripcion="CASO ERROR: Carencia específica insuficiente (5 meses en últimos 6 años)",
        entrada={
            "fecha_nacimiento": "1960-12-10",
            "fecha_jubilacion_deseada": "2024-12-10",
            "sexo": "M",
            "carencia_generica": 12775,  # 35 años cotizados
            "carencia_especifica": 150,  # Solo 5 meses (insuficiente)
            "base_reguladora": 2650.80,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por carencia específica insuficiente (<6 meses)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_004_ERROR_Anticipacion_Excesiva_5_5_Años",
        descripcion="CASO ERROR: Anticipación excesiva 5.5 años (debe fallar por >4 años)",
        entrada={
            "fecha_nacimiento": "1963-04-15",
            "fecha_jubilacion_deseada": "2024-04-15",  # 61 años (5.5 años antes ordinaria)
            "sexo": "M",
            "carencia_generica": 12775,  # 35 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2850.75,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (5.5 años > 4 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_005_Trabajadora_63_Años_40_Cotizados",
        descripcion="Trabajadora de 63 años con 40 años cotizados - caso típico",
        entrada={
            "fecha_nacimiento": "1961-09-25",
            "fecha_jubilacion_deseada": "2024-09-25",  # 63 años
            "sexo": "F",
            "carencia_generica": 14600,  # 40 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 3180.40,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 40 años = 100%
            porcentaje_anticipada=95.20,  # Menos reducción que voluntaria
            pension_final=3027.74,
            observaciones="Caso típico JAI - trabajadora 63 años",
        ),
    ),

    TestCase(
        nombre="JAI_005b_ERROR_Anticipacion_4_5_Años",
        descripcion="CASO ERROR: Anticipación excesiva 4.5 años (debe fallar por >4 años)",
        entrada={
            "fecha_nacimiento": "1962-04-15",
            "fecha_jubilacion_deseada": "2024-04-15",  # 62 años (4.5 años antes ordinaria)
            "sexo": "M",
            "carencia_generica": 12775,  # 35 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2850.75,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (4.5 años > 4 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_006_Trabajador_62_Años_42_Cotizados",
        descripcion="Trabajador de 62 años con 42 años cotizados - caso válido",
        entrada={
            "fecha_nacimiento": "1962-01-10",
            "fecha_jubilacion_deseada": "2024-01-10",  # 62 años
            "sexo": "M",
            "carencia_generica": 15340,  # 42 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 3450.60,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 500,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 42 años = 100%
            porcentaje_anticipada=94.80,  # Menos anticipación, menos reducción
            pension_final=3267.60,  # Aplicado tope máximo
            observaciones="JAI válida - 62 años con buena cotización",
        ),
    ),

    TestCase(
        nombre="JAI_007_ERROR_Edad_Demasiado_Joven",
        descripcion="CASO ERROR: JAI solicitada antes de los 60 años (59 años)",
        entrada={
            "fecha_nacimiento": "1965-06-20",
            "fecha_jubilacion_deseada": "2024-06-20",  # 59 años (muy joven)
            "sexo": "M",
            "carencia_generica": 13870,  # 38 años cotizados
            "carencia_especifica": 1460,  # 4 años
            "base_reguladora": 2750.90,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado: edad demasiado joven para JAI",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_008_Trabajadora_Base_Alta_Tope",
        descripcion="Trabajadora con base reguladora alta - verificar tope máximo",
        entrada={
            "fecha_nacimiento": "1962-11-30",
            "fecha_jubilacion_deseada": "2024-11-30",  # 62 años
            "sexo": "F",
            "carencia_generica": 16425,  # 45 años cotizados
            "carencia_especifica": 2190,  # 6 años
            "base_reguladora": 4500.00,  # Base muy alta
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 45 años = 100%
            porcentaje_anticipada=93.60,  # 24 meses de anticipación
            pension_final=3267.60,  # Aplicado tope máximo
            observaciones="JAI con base alta - aplicado tope máximo",
        ),
    ),

    TestCase(
        nombre="JAI_009_ERROR_Anticipacion_5_5_Años",
        descripcion="CASO ERROR: Anticipación excesiva 5.5 años (debe fallar por >4 años)",
        entrada={
            "fecha_nacimiento": "1963-02-28",
            "fecha_jubilacion_deseada": "2024-02-28",  # 61 años (5.5 años antes ordinaria)
            "sexo": "M",
            "carencia_generica": 12045,  # 33 años exactos
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2100.25,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (5.5 años > 4 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_010_ERROR_Base_Reguladora_Cero",
        descripcion="CASO ERROR: JAI con base reguladora cero (datos incorrectos)",
        entrada={
            "fecha_nacimiento": "1961-08-15",
            "fecha_jubilacion_deseada": "2024-08-15",  # 63 años
            "sexo": "F",
            "carencia_generica": 14235,  # 39 años cotizados
            "carencia_especifica": 1460,  # 4 años
            "base_reguladora": 0.00,  # Base cero (error)
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado: base reguladora no puede ser cero",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_011_Trabajador_44_Años_Cotizados",
        descripcion="Trabajador con 44 años cotizados - coeficientes más favorables",
        entrada={
            "fecha_nacimiento": "1962-05-20",
            "fecha_jubilacion_deseada": "2024-05-20",  # 62 años
            "sexo": "M",
            "carencia_generica": 16060,  # 44 años
            "carencia_especifica": 1825,  # 5 años
            "base_reguladora": 3650.80,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 1200,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 44 años = 100%
            porcentaje_anticipada=94.80,  # Coeficientes favorables por +44 años
            pension_final=3461.36,
            observaciones="JAI con carrera larga - coeficientes favorables",
        ),
    ),

    TestCase(
        nombre="JAI_012_ERROR_Anticipacion_5_5_Años_v2",
        descripcion="CASO ERROR: Anticipación excesiva 5.5 años (debe fallar por >4 años)",
        entrada={
            "fecha_nacimiento": "1963-10-12",
            "fecha_jubilacion_deseada": "2024-10-12",  # 61 años (5.5 años antes ordinaria)
            "sexo": "F",
            "carencia_generica": 13505,  # 37 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2980.50,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 6500,  # Rentas altas
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (5.5 años > 4 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_013_Anticipacion_12_Meses",
        descripcion="JAI con anticipación mínima de 12 meses",
        entrada={
            "fecha_nacimiento": "1960-03-15",
            "fecha_jubilacion_deseada": "2025-03-15",  # 65 años (12 meses antes ordinaria)
            "sexo": "M",
            "carencia_generica": 15695,  # 43 años
            "carencia_especifica": 1460,  # 4 años
            "base_reguladora": 3200.00,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 800,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 43 años = 100%
            porcentaje_anticipada=97.20,  # Solo 12 meses de reducción
            pension_final=3110.40,
            observaciones="JAI anticipación mínima - 12 meses",
        ),
    ),

    TestCase(
        nombre="JAI_014_ERROR_Carencia_32_Años",
        descripcion="CASO ERROR: JAI con 32 años cotizados (insuficiente)",
        entrada={
            "fecha_nacimiento": "1964-01-25",
            "fecha_jubilacion_deseada": "2024-01-25",  # 60 años
            "sexo": "M",
            "carencia_generica": 11680,  # 32 años (insuficiente)
            "carencia_especifica": 1095,  # 3 años
            "base_reguladora": 2400.00,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado: carencia insuficiente para JAI",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_015_ERROR_Anticipacion_4_5_Años_v2",
        descripcion="CASO ERROR: Anticipación excesiva 4.5 años (debe fallar por >4 años)",
        entrada={
            "fecha_nacimiento": "1962-12-05",
            "fecha_jubilacion_deseada": "2024-12-05",  # 62 años (4.5 años antes ordinaria)
            "sexo": "F",
            "carencia_generica": 13140,  # 36 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 720.30,  # Base muy baja
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (4.5 años > 4 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAI_016_Trabajador_63_Años_2_Años_Especifica",
        descripcion="Trabajador con exactamente 2 años de carencia específica",
        entrada={
            "fecha_nacimiento": "1961-07-10",
            "fecha_jubilacion_deseada": "2024-07-10",  # 63 años
            "sexo": "M",
            "carencia_generica": 14600,  # 40 años
            "carencia_especifica": 730,  # Exactamente 2 años
            "base_reguladora": 2750.80,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 300,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 40 años = 100%
            porcentaje_anticipada=95.20,  # 24 meses anticipación
            pension_final=2619.00,
            observaciones="JAI límite carencia específica - 2 años exactos",
        ),
    ),

    TestCase(
        nombre="JAI_017_Trabajadora_45_Años_Cotizados",
        descripcion="Trabajadora con carrera laboral muy larga - 45 años cotizados",
        entrada={
            "fecha_nacimiento": "1961-04-30",
            "fecha_jubilacion_deseada": "2024-04-30",  # 63 años
            "sexo": "F",
            "carencia_generica": 16425,  # 45 años
            "carencia_especifica": 2190,  # 6 años
            "base_reguladora": 3850.90,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 45 años = 100%
            porcentaje_anticipada=95.20,  # 24 meses con coeficientes favorables
            pension_final=3267.60,  # Aplicado tope máximo
            observaciones="JAI carrera muy larga - aplicado tope",
        ),
    ),

    TestCase(
        nombre="JAI_018_Trabajador_63_Años_39_Cotizados",
        descripcion="Trabajador de 63 años con 39 años cotizados - caso válido",
        entrada={
            "fecha_nacimiento": "1961-09-15",
            "fecha_jubilacion_deseada": "2024-09-15",  # 63 años
            "sexo": "M",
            "carencia_generica": 14235,  # 39 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2650.75,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=95.20,
            pension_final=2523.81,
            observaciones="JAI válida - trabajador 63 años",
        ),
    ),

    TestCase(
        nombre="JAI_019_Trabajador_Anticipacion_36_Meses",
        descripcion="Trabajador con anticipación de 36 meses - caso intermedio",
        entrada={
            "fecha_nacimiento": "1961-01-20",
            "fecha_jubilacion_deseada": "2024-01-20",  # 63 años (36 meses antes)
            "sexo": "M",
            "carencia_generica": 15340,  # 42 años
            "carencia_especifica": 1825,  # 5 años
            "base_reguladora": 3100.45,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 1500,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 42 años = 100%
            porcentaje_anticipada=92.40,  # 36 meses con coeficientes favorables
            pension_final=2864.82,
            observaciones="JAI anticipación intermedia - 36 meses",
        ),
    ),

    TestCase(
        nombre="JAI_020_Trabajadora_Edad_Limite_Superior",
        descripcion="Trabajadora en límite superior de edad - 64 años",
        entrada={
            "fecha_nacimiento": "1960-12-31",
            "fecha_jubilacion_deseada": "2024-12-31",  # 64 años (12 meses antes)
            "sexo": "F",
            "carencia_generica": 13870,  # 38 años
            "carencia_especifica": 1095,  # 3 años
            "base_reguladora": 2890.60,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 400,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 38 años = 100%
            porcentaje_anticipada=97.20,  # Solo 12 meses de reducción
            pension_final=2810.86,
            observaciones="JAI edad límite superior - mínima anticipación",
        ),
    ),

] 