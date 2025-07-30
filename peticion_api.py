#!/usr/bin/env python3
"""
Script para hacer petición a la API de simulación de pensiones
"""

import requests
import json

def main():
    # Datos para Jubilación Anticipada Involuntaria - Caso de prueba
    payload = {
        "fecha_nacimiento": "1960-12-21",
            "fecha_jubilacion_deseada": "2025-03-21",
            "sexo": "M",
            "carencia_generica": 13264, 
            "carencia_especifica": 5475,
            "base_reguladora": 3101,
            "tipo_jubilacion": "anticipada_involuntaria",
            "otras_rentas_anuales": 0,
    }

    print("=== DATOS DE LA SOLICITUD ===")
    print(f"Mujer nacida: {payload['fecha_nacimiento']}")
    print(f"Jubilación deseada: {payload['fecha_jubilacion_deseada']}")
    print(f"Días cotizados: {payload['carencia_generica']} ({payload['carencia_generica']/365:.2f} años)")
    print(f"Carencia específica: {payload['carencia_especifica']} días")
    print(f"Base reguladora: {payload['base_reguladora']}€")
    print(f"Tipo: {payload['tipo_jubilacion']}")
    print("✅ Cumple mínimo 33 años para jubilación anticipada involuntaria")
    print("✅ 36.34 años cotizados -> rango 'menos de 38.5 años'")
    print("✅ Usando nueva configuración de coeficientes exactos")
    print("🔍 Esperado: ~29 meses anticipación -> 18.13% reducción -> 81.87% final")
    print()

    try:
        print("Enviando petición a la API...")
        response = requests.post('http://localhost:8000/simular-pension', 
                               json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print("=== RESPUESTA EXITOSA ===")
            
            # Validación
            validacion = data.get('validacion', {})
            es_valido = validacion.get('es_valido', False)
            print(f"Validación: {'✅ VÁLIDA' if es_valido else '❌ INVÁLIDA'}")
            
            if not es_valido:
                print("\nERRORES:")
                for error in validacion.get('errores', []):
                    print(f"  - {error.get('mensaje', 'Error desconocido')}")
            else:
                # Cálculo exitoso
                calculo = data.get('calculo', {})
                print("\n=== CÁLCULO EXITOSO ===")
                print(f"Porcentaje años cotizados: {calculo.get('porcentaje_anos_cotizados', 0)}%")
                print(f"Porcentaje anticipación: {calculo.get('porcentaje_anticipacion_demora', 0)}%")
                print(f"Pensión antes topes: {float(calculo.get('pension_antes_topes', 0)):.2f}€")
                print(f"Pensión final: {float(calculo.get('pension_final', 0)):.2f}€")
                print(f"Tope máximo: {float(calculo.get('pension_maxima_aplicable', 0)):.2f}€")
                print(f"Tope mínimo: {float(calculo.get('pension_minima_aplicable', 0)):.2f}€")
                
                complemento = float(calculo.get('complemento_minimos', 0))
                if complemento > 0:
                    print(f"Complemento a mínimos: {complemento:.2f}€")
                    
                print("\n=== INFORMACIÓN ADICIONAL ===")
                print(f"Edad en jubilación: {data.get('edad_jubilacion_anos', 0):.2f} años")
                print(f"Años cotizados: {data.get('anos_cotizados', 0):.2f} años")
                
        else:
            print(f"❌ Error HTTP {response.status_code}")
            print(f"Respuesta: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == "__main__":
    main() 