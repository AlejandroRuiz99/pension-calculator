#!/usr/bin/env python3
"""
📋 TEST CASES - JUBILACIÓN ANTICIPADA VOLUNTARIA
===============================================

Casos de prueba específicos para validar cálculos de jubilación anticipada voluntaria.
"""

from test_runner import ResultadoEsperadoTest, TestCase

# ============================================================================
# TEST CASES - JUBILACIÓN ANTICIPADA VOLUNTARIA  
# ============================================================================

test_cases_anticipada_voluntaria = [
    TestCase(
        nombre="JAV_001_ERROR_Anticipacion_Excesiva_48_Meses",
        descripcion="CASO ERROR: Anticipación excesiva 48 meses (debe fallar por >24 meses)",
        entrada={
            "fecha_nacimiento": "1963-05-15",
            "fecha_jubilacion_deseada": "2024-05-15",  # 61 años (48 meses antes)
            "sexo": "M",
            "carencia_generica": 14235,  # 39 años cotizados
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 3800.85,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (48 meses > 24 meses)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_002_ERROR_Anticipacion_Excesiva_36_Meses",
        descripcion="CASO ERROR: Anticipación excesiva 36 meses (debe fallar por >24 meses)",
        entrada={
            "fecha_nacimiento": "1962-03-10",
            "fecha_jubilacion_deseada": "2024-03-10",  # 62 años (36 meses antes)
            "sexo": "M",
            "carencia_generica": 13870,  # 38 años cotizados
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2845.50,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (36 meses > 24 meses)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_003_ERROR_Carencia_Insuficiente",
        descripcion="CASO ERROR: Carencia insuficiente 34.98 años (debe fallar por <35 años)",
        entrada={
            "fecha_nacimiento": "1962-01-15",
            "fecha_jubilacion_deseada": "2025-01-15",
            "sexo": "F",
            "carencia_generica": 12775,  # 34.98 años (insuficiente)
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2650.30,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por carencia insuficiente (34.98 años < 35 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_004_Trabajador_64_años",
        descripcion="Trabajador de 64 años con 42 años cotizados - caso del PDF JAV3",
        entrada={
            "fecha_nacimiento": "1960-06-20",
            "fecha_jubilacion_deseada": "2024-06-20",
            "sexo": "M",
            "carencia_generica": 15340,  # 42 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 3150.75,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 42 años = 100%
            porcentaje_anticipada=98.50,  # Valor real de la API
            pension_final=3103.49,  # Valor real de la API
            observaciones="Caso extraído de PDF JAV 3 - OPCIÓN 1",
        ),
    ),

    TestCase(
        nombre="JAV_005_Trabajador_65_años",
        descripcion="Trabajador de 65 años con 40 años cotizados - caso del PDF JAV4",
        entrada={
            "fecha_nacimiento": "1959-08-25",
            "fecha_jubilacion_deseada": "2024-08-25",
            "sexo": "M",
            "carencia_generica": 14600,  # 40 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2980.40,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 40 años = 100%
            porcentaje_anticipada=99.87,  # Valor real de la API
            pension_final=2976.53,  # Valor real de la API
            observaciones="Caso extraído de PDF JAV 4 - OPCIÓN 1",
        ),
    ),

    TestCase(
        nombre="JAV_006_ERROR_Anticipacion_Excesiva_36_Meses_v2",
        descripcion="CASO ERROR: Anticipación excesiva 36 meses (debe fallar por >24 meses)",
        entrada={
            "fecha_nacimiento": "1963-02-14",
            "fecha_jubilacion_deseada": "2025-02-14",  # 62 años (36 meses antes)
            "sexo": "F",
            "carencia_generica": 13140,  # 36 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 2420.60,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (36 meses > 24 meses)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_007_Caso_Limite_Base_Alta",
        descripcion="Caso límite con base reguladora alta - jubilación a los 63 años",
        entrada={
            "fecha_nacimiento": "1961-11-30",
            "fecha_jubilacion_deseada": "2024-11-30",
            "sexo": "M",
            "carencia_generica": 15705,  # 43 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 4200.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 43 años = 100%
            porcentaje_anticipada=83.0,  # Valor real de la API
            pension_final=3267.60,  # Valor real de la API (aplicado tope)
            observaciones="Caso con base alta para verificar límites",
        ),
    ),

    TestCase(
        nombre="JAV_008_ERROR_Doble_Violacion",
        descripcion="CASO ERROR: Anticipación excesiva + carencia insuficiente (debe fallar)",
        entrada={
            "fecha_nacimiento": "1964-04-10",
            "fecha_jubilacion_deseada": "2026-04-10",  # 62 años (36 meses antes + carencia insuf.)
            "sexo": "M",
            "carencia_generica": 12775,  # 34.98 años (insuficiente)
            "carencia_especifica": 5110,  # 14 años
            "base_reguladora": 1850.25,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por múltiples violaciones",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_009_Trabajadora_Cotizacion_Larga",
        descripcion="Trabajadora con cotización muy larga - 45 años cotizados",
        entrada={
            "fecha_nacimiento": "1957-09-15",
            "fecha_jubilacion_deseada": "2022-09-15",
            "sexo": "F",
            "carencia_generica": 16435,  # 45 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 3680.90,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,  # 45 años = 100%
            porcentaje_anticipada=100.0,  # Valor real de la API
            pension_final=3267.60,  # Valor real de la API (aplicado tope)
            observaciones="Trabajadora con cotización excepcional",
        ),
    ),

    TestCase(
        nombre="JAV_010_ERROR_Anticipacion_Excesiva_36_Meses_v3",
        descripcion="CASO ERROR: Anticipación excesiva 36 meses (debe fallar por >24 meses)",
        entrada={
            "fecha_nacimiento": "1965-12-01",
            "fecha_jubilacion_deseada": "2027-12-01",  # 62 años (36 meses antes)
            "sexo": "M",
            "carencia_generica": 14965,  # 41 años
            "carencia_especifica": 5475,  # 15 años
            "base_reguladora": 3250.75,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado por anticipación excesiva (36 meses > 24 meses)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_011_Caso_Random",
        descripcion="Caso aleatorio para pruebas adicionales",
        entrada={
            "fecha_nacimiento": "1967-06-24",
            "fecha_jubilacion_deseada": "2031-06-24",  
            "sexo": "M",
            "carencia_generica": 16370,  
            "carencia_especifica": 5442,  
            "base_reguladora": 1090.75,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=98.90,  # Valor real de la API
            pension_final=1078.75,  # Valor real de la API
            observaciones="Caso aleatorio de validación",
            espera_error=False
        ),
    ),

    # ===================================================================
    # NUEVOS TEST CASES - CASOS ADICIONALES PARA PRUEBAS EXHAUSTIVAS
    # ===================================================================
    
    TestCase(
        nombre="JAV_012_ERROR_Anticipacion_Excesiva_29_Meses",
        descripcion="ERROR - JAV con 35 años cotizados y anticipación excesiva (29.5 meses > 24)",
        entrada={
            "fecha_nacimiento": "1960-06-15",
            "fecha_jubilacion_deseada": "2024-06-15",  # 64 años (29.5 meses antes ordinaria 66.5)
            "sexo": "M",
            "carencia_generica": 12775,  # Exactamente 35 años (35 * 365)
            "carencia_especifica": 2555,  # 7 años en últimos 15
            "base_reguladora": 2200.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.0,
            observaciones="Error esperado: anticipación 29.5 meses > 24 meses máximo",
            espera_error=True
        ),
    ),
    
    TestCase(
        nombre="JAV_013_Anticipacion_Maxima_24_Meses",
        descripcion="JAV - Máxima anticipación permitida (24 meses)",
        entrada={
            "fecha_nacimiento": "1960-03-10",
            "fecha_jubilacion_deseada": "2025-03-10",  # 65 años exactos
            "sexo": "M",
            "carencia_generica": 15695,  # 43 años cotizados
            "carencia_especifica": 5478,  # 15 años en últimos 15
            "base_reguladora": 2800.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 2500,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=99.87,  # Valor real obtenido de la API
            pension_final=2796.36,  # Valor real obtenido de la API
            observaciones="Test anticipación máxima JAV",
            espera_error=False
        ),
    ),
    
    TestCase(
        nombre="JAV_014_Carrera_Muy_Larga_45_Años",
        descripcion="JAV - Carrera laboral muy larga (45 años cotizados)",
        entrada={
            "fecha_nacimiento": "1958-12-01",
            "fecha_jubilacion_deseada": "2024-12-01",  # 66 años
            "sexo": "M",
            "carencia_generica": 16425,  # 45 años cotizados
            "carencia_especifica": 5478,  # 15 años en últimos 15
            "base_reguladora": 3200.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=100.0,  # Valor real de la API
            pension_final=3200.00,  # Valor real de la API
            observaciones="Test carrera laboral muy larga JAV",
            espera_error=False
        ),
    ),
    
    TestCase(
        nombre="JAV_015_ERROR_34_Años_Insuficientes",
        descripcion="ERROR - JAV con 34 años cotizados (insuficiente)",
        entrada={
            "fecha_nacimiento": "1963-08-20",
            "fecha_jubilacion_deseada": "2025-08-20",  # 62 años
            "sexo": "F",
            "carencia_generica": 12410,  # 34 años (insuficiente)
            "carencia_especifica": 2555,  # 7 años en últimos 15
            "base_reguladora": 1800.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.00,
            observaciones="Error: Carencia insuficiente para JAV",
            espera_error=True  # Debe fallar por carencia < 35 años
        ),
    ),
    
    TestCase(
        nombre="JAV_016_ERROR_Exceso_Anticipacion_30_Meses",
        descripcion="ERROR - JAV con 30 meses de anticipación (excesiva)",
        entrada={
            "fecha_nacimiento": "1962-01-15",
            "fecha_jubilacion_deseada": "2024-07-15",  # 62.5 años
            "sexo": "M",
            "carencia_generica": 14600,  # 40 años cotizados
            "carencia_especifica": 4380,  # 12 años en últimos 15
            "base_reguladora": 2400.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 1000,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.00,
            observaciones="Error: Anticipación excesiva (>24 meses)",
            espera_error=True  # Debe fallar por anticipación > 24 meses
        ),
    ),

    TestCase(
        nombre="JAV_017_Trabajadora_63_Años_37_Cotizados",
        descripcion="Trabajadora de 63 años con 37 años cotizados - anticipación 24 meses",
        entrada={
            "fecha_nacimiento": "1959-04-12",
            "fecha_jubilacion_deseada": "2024-04-12",  # 65 años (edad ordinaria)
            "sexo": "F",
            "carencia_generica": 13505,  # 37 años cotizados
            "carencia_especifica": 4745,  # 13 años en últimos 15
            "base_reguladora": 2650.80,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 500,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=88.75,  # Valor real de la API
            pension_final=2352.58,  # Valor real de la API
            observaciones="Trabajadora con carencia suficiente JAV",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_018_Base_Reguladora_Minima",
        descripcion="JAV con base reguladora muy baja - test límites inferiores",
        entrada={
            "fecha_nacimiento": "1960-09-30",
            "fecha_jubilacion_deseada": "2024-09-30",  # 64 años (12 meses antes ordinaria)
            "sexo": "M",
            "carencia_generica": 14235,  # 39 años cotizados
            "carencia_especifica": 3650,  # 10 años en últimos 15
            "base_reguladora": 800.50,  # Base muy baja
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=98.50,  # Valor real de la API
            pension_final=788.49,  # Valor real de la API
            observaciones="Test base reguladora mínima JAV",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_019_ERROR_Carencia_Especifica_Insuficiente",
        descripcion="ERROR - JAV con carencia específica insuficiente (1 año en últimos 15)",
        entrada={
            "fecha_nacimiento": "1960-11-05",
            "fecha_jubilacion_deseada": "2024-11-05",  # 64 años
            "sexo": "F",
            "carencia_generica": 15340,  # 42 años cotizados
            "carencia_especifica": 365,  # Solo 1 año en últimos 15 (insuficiente)
            "base_reguladora": 2900.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.00,
            observaciones="Error: Carencia específica insuficiente (<2 años)",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_020_Anticipacion_Minima_1_Mes",
        descripcion="JAV con anticipación mínima de 1 mes - límite inferior",
        entrada={
            "fecha_nacimiento": "1958-07-20",
            "fecha_jubilacion_deseada": "2024-06-20",  # 65 años 11 meses (1 mes antes)
            "sexo": "M",
            "carencia_generica": 16790,  # 46 años cotizados
            "carencia_especifica": 5475,  # 15 años en últimos 15
            "base_reguladora": 3850.75,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 1200,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=100.0,  # Valor real de la API
            pension_final=3267.60,  # Aplicado tope máximo
            observaciones="Test anticipación mínima 1 mes JAV",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_021_Trabajador_38_Años_Cotizados",
        descripcion="Trabajador con 38 años cotizados - jubilación a 64 años",
        entrada={
            "fecha_nacimiento": "1959-12-31",
            "fecha_jubilacion_deseada": "2023-12-31",  # 64 años (12 meses antes ordinaria)
            "sexo": "M",
            "carencia_generica": 13870,  # 38 años cotizados
            "carencia_especifica": 5110,  # 14 años en últimos 15
            "base_reguladora": 3250.40,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 800,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=98.50,  # Valor real de la API
            pension_final=3201.64,  # Valor real de la API
            observaciones="Trabajador con 38 años cotizados JAV",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_022_ERROR_Edad_Demasiado_Joven",
        descripcion="ERROR - JAV solicitada a edad muy temprana (58 años)",
        entrada={
            "fecha_nacimiento": "1966-03-15",
            "fecha_jubilacion_deseada": "2024-03-15",  # 58 años (muy joven)
            "sexo": "F",
            "carencia_generica": 15705,  # 43 años cotizados
            "carencia_especifica": 5475,  # 15 años en últimos 15
            "base_reguladora": 2780.90,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.00,
            observaciones="Error: Edad demasiado joven para JAV",
            espera_error=True
        ),
    ),

    TestCase(
        nombre="JAV_023_Otras_Rentas_Altas",
        descripcion="JAV con otras rentas anuales altas - test compatibilidad",
        entrada={
            "fecha_nacimiento": "1961-08-10",
            "fecha_jubilacion_deseada": "2024-08-10",  # 63 años
            "sexo": "M",
            "carencia_generica": 14965,  # 41 años cotizados
            "carencia_especifica": 4380,  # 12 años en últimos 15
            "base_reguladora": 3100.00,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 8000,  # Rentas altas
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=95.17,  # Valor actualizado de la API
            pension_final=2950.27,  # Valor actualizado de la API
            observaciones="JAV con otras rentas altas",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_024_Carencia_Exacta_2_Años_Especifica",
        descripcion="JAV con exactamente 2 años de carencia específica (límite mínimo)",
        entrada={
            "fecha_nacimiento": "1959-02-28",
            "fecha_jubilacion_deseada": "2023-02-28",  # 64 años (12 meses antes ordinaria)
            "sexo": "F",
            "carencia_generica": 13140,  # 36 años cotizados
            "carencia_especifica": 730,  # Exactamente 2 años
            "base_reguladora": 2400.60,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 300,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=98.86,  # Valor actualizado de la API
            porcentaje_anticipada=97.69,  # Valor actualizado de la API
            pension_final=2318.41,  # Valor actualizado de la API
            observaciones="Test carencia específica mínima JAV",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_025_Trabajador_40_Años_Anticipacion_6_Meses",
        descripcion="Trabajador de 40 años cotizados con 6 meses de anticipación",
        entrada={
            "fecha_nacimiento": "1959-01-15",
            "fecha_jubilacion_deseada": "2024-07-15",  # 65 años 6 meses (6 meses antes)
            "sexo": "M",
            "carencia_generica": 14600,  # 40 años cotizados
            "carencia_especifica": 4015,  # 11 años en últimos 15
            "base_reguladora": 2850.25,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=99.87,  # Valor real de la API
            pension_final=2846.54,  # Valor real de la API
            observaciones="JAV con 6 meses anticipación",
            espera_error=False
        ),
    ),

    TestCase(
        nombre="JAV_026_ERROR_Base_Reguladora_Cero",
        descripcion="ERROR - JAV con base reguladora cero (datos incorrectos)",
        entrada={
            "fecha_nacimiento": "1961-05-20",
            "fecha_jubilacion_deseada": "2024-05-20",  # 63 años
            "sexo": "F",
            "carencia_generica": 13870,  # 38 años cotizados
            "carencia_especifica": 3285,  # 9 años en últimos 15
            "base_reguladora": 0.00,  # Base cero (error)
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0,
        },
        esperado=ResultadoEsperadoTest(
            porcentaje_aplicado=0.0,
            porcentaje_anticipada=0.0,
            pension_final=0.00,
            observaciones="Error: Base reguladora no puede ser cero",
            espera_error=True
        ),
    ),

] 