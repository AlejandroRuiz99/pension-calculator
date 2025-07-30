#!/usr/bin/env python3
"""
Script para convertir los test cases generados automáticamente al formato correcto
"""

# Importar modelos centralizados
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'tests'))
from test_runner import ResultadoEsperadoTest as ResultadoEsperado, TestCase

def arreglar_formato_test_cases():
    archivo = "ejemplos/test_cases.py"
    
    # Leer archivo
    with open(archivo, "r", encoding="utf-8") as f:
        contenido = f.read()
    
    # Buscar y eliminar todos los test cases generados automáticamente (desde "# Test cases extraídos de PDFs")
    inicio_auto = contenido.find("# Test cases extraídos de PDFs")
    if inicio_auto != -1:
        # Mantener solo la parte antes de los test cases automáticos
        contenido_limpio = contenido[:inicio_auto]
        
        # Asegurar que termina correctamente
        if not contenido_limpio.rstrip().endswith(']'):
            contenido_limpio = contenido_limpio.rstrip() + '\n]\n'
    else:
        contenido_limpio = contenido
    
    # Agregar test cases manuales de ejemplo basados en los PDFs extraídos
    test_cases_manuales = '''
    # ========================================================================
    # TEST CASES EXTRAÍDOS DE PDFs (formato manual)
    # ========================================================================
    
    TestCase(
        nombre="blanca_ramos_ordinaria",
        descripcion="Blanca Ramos - Jubilación ordinaria 65 años (extraído de PDF)",
        entrada={
            "fecha_nacimiento": "1963-02-23",
            "fecha_jubilacion_deseada": "2029-01-23",
            "sexo": "F",
            "carencia_generica": 14166,
            "carencia_especifica": 5472,
            "base_reguladora": "2869.64",
            "tipo_jubilacion": "ordinaria",
            "otras_rentas_anuales": "0"
        },
        esperado=ResultadoEsperado(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=100.0,
            pension_final=2869.64,
            observaciones="Jubilación ordinaria extraída de PDF - Blanca Ramos"
        )
    ),
    
    TestCase(
        nombre="avelino_tendero_anticipada_voluntaria",
        descripcion="Avelino Tendero - Jubilación anticipada voluntaria 63 años (extraído de PDF)",
        entrada={
            "fecha_nacimiento": "1962-02-14",
            "fecha_jubilacion_deseada": "2025-08-14",
            "sexo": "M",
            "carencia_generica": 13558,
            "carencia_especifica": 5480,
            "base_reguladora": "3609.20",
            "tipo_jubilacion": "anticipada_voluntaria",
            "datos_anticipada_voluntaria": {
                "penalizacion_aplicable": True
            },
            "otras_rentas_anuales": "0"
        },
        esperado=ResultadoEsperado(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=91.20,
            pension_final=3131.67,
            observaciones="Jubilación anticipada voluntaria - pensión topada"
        )
    ),
    
    TestCase(
        nombre="jesus_gonzalez_demorada",
        descripcion="Jesús González - Jubilación demorada 66 años (extraído de PDF)",
        entrada={
            "fecha_nacimiento": "1962-05-16",
            "fecha_jubilacion_deseada": "2028-05-16",
            "sexo": "M",
            "carencia_generica": 17805,
            "carencia_especifica": 5479,
            "base_reguladora": "3471.23",
            "tipo_jubilacion": "demorada",
            "datos_demorada": {
                "meses_retraso": 12
            },
            "otras_rentas_anuales": "0"
        },
        esperado=ResultadoEsperado(
            porcentaje_aplicado=100.0,
            porcentaje_anticipada=104.0,
            pension_final=3618.52,
            observaciones="Jubilación demorada con incremento del 4% + tanto alzado"
        )
    ),
    
    TestCase(
        nombre="antonio_rodriguez_anticipada_involuntaria_casos_varios",
        descripcion="Antonio Rodriguez - Varios casos de jubilación anticipada involuntaria",
        entrada={
            "fecha_nacimiento": "1960-12-21",
            "fecha_jubilacion_deseada": "2025-03-21",
            "sexo": "M",
            "carencia_generica": 13264,
            "carencia_especifica": 5477,
            "base_reguladora": "3101.46",
            "tipo_jubilacion": "anticipada_involuntaria",
            "datos_anticipada_involuntaria": {
                "causa_cese": "despido_colectivo_art_51",
                "meses_inscrito_desempleo": 6
            },
            "otras_rentas_anuales": "0"
        },
        esperado=ResultadoEsperado(
            porcentaje_aplicado=99.62,
            porcentaje_anticipada=83.75,
            pension_final=2587.61,
            observaciones="Jubilación anticipada involuntaria extraída de múltiples PDFs"
        )
    )

]'''
    
    # Reemplazar el final del archivo
    if contenido_limpio.rstrip().endswith(']'):
        contenido_limpio = contenido_limpio.rstrip()[:-1] + ',' + test_cases_manuales
    else:
        contenido_limpio = contenido_limpio + test_cases_manuales
    
    # Escribir archivo corregido
    with open(archivo, "w", encoding="utf-8") as f:
        f.write(contenido_limpio)
    
    print("✅ Archivo test_cases.py convertido al formato correcto")

if __name__ == "__main__":
    arreglar_formato_test_cases() 