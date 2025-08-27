#!/usr/bin/env python3
"""
🧪 RUNNER SIMPLE PARA TESTS INDIVIDUALES
========================================

Script para ejecutar test cases individuales sin levantar la API.
"""

import sys
import json
from pathlib import Path
from datetime import datetime, date

# Agregar el directorio padre al path para importar módulos
sys.path.append(str(Path(__file__).parent.parent))

from models.pension_models import SolicitudPension, TipoJubilacion
from engine.pension_rules import PensionRulesEngine


def convertir_string_a_date(fecha_str):
    """Convierte string YYYY-MM-DD a objeto date"""
    return datetime.strptime(fecha_str, "%Y-%m-%d").date()


def ejecutar_test_simple(archivo_json):
    """Ejecuta un test simple desde archivo JSON"""
    
    print(f"🧪 Ejecutando test simple: {archivo_json}")
    print("=" * 60)
    
    try:
        # Leer archivo JSON
        with open(archivo_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        entrada = data['entrada']
        
        # Mostrar entrada
        print("\n📄 ENTRADA:")
        print(json.dumps(entrada, indent=2, ensure_ascii=False))
        
        # Crear solicitud
        solicitud = SolicitudPension(
            fecha_nacimiento=convertir_string_a_date(entrada['fecha_nacimiento']),
            fecha_jubilacion_deseada=convertir_string_a_date(entrada['fecha_jubilacion_deseada']),
            sexo=entrada['sexo'],
            carencia_generica=entrada['carencia_generica'],
            carencia_especifica=entrada['carencia_especifica'],
            base_reguladora=entrada['base_reguladora'],
            tipo_jubilacion=TipoJubilacion(entrada['tipo_jubilacion']),
            otras_rentas_anuales=entrada['otras_rentas_anuales'],
            datos_parcial=entrada.get('datos_parcial'),
            datos_demorada=entrada.get('datos_demorada')
        )
        
        # Ejecutar cálculo
        engine = PensionRulesEngine()
        resultado = engine.simular_pension(solicitud)
        
        # Mostrar resultado
        print(f"\n✅ RESULTADO:")
        print(f"   Válido: {resultado.validacion.es_valido}")
        
        if resultado.validacion.es_valido:
            calculo = resultado.calculo
            print(f"   Pensión final: €{calculo.pension_final}")
            print(f"   Porcentaje años cotizados: {calculo.porcentaje_anos_cotizados:.1f}%")
            print(f"   Porcentaje anticipación/demora: {calculo.porcentaje_anticipacion_demora:.1f}%")
            
            if hasattr(calculo, 'datos_especificos') and calculo.datos_especificos:
                datos = calculo.datos_especificos
                print(f"   Datos específicos:")
                for clave, valor in datos.items():
                    if clave == 'tanto_alzado' and valor and valor > 0:
                        print(f"     💰 Tanto alzado (pago único): €{valor:.2f}")
                    elif clave == 'opcion_incremento':
                        print(f"     📋 Opción de incremento: {valor}")
                    elif clave == 'meses_demora':
                        print(f"     ⏰ Meses de demora: {valor}")
                    elif clave != 'pension_antes_topes' and clave != 'complemento_minimos' and clave != 'tope_maximo_aplicado':
                        print(f"     • {clave}: {valor}")
        else:
            print(f"   ❌ Errores: {[error.mensaje for error in resultado.validacion.errores]}")
        
        print(f"\n📊 REGLAS APLICADAS:")
        for regla in resultado.reglas_aplicadas:
            print(f"   • {regla}")
        
        return resultado
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return None


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python test_simple_runner.py <archivo_test.json>")
        sys.exit(1)
    
    archivo = sys.argv[1]
    resultado = ejecutar_test_simple(archivo)
    
    if resultado and resultado.validacion.es_valido:
        sys.exit(0)
    else:
        sys.exit(1)
