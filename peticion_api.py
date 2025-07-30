#!/usr/bin/env python3
"""
Script para hacer petición a la API de simulación de pensiones
"""

import requests
import json

def main():
    # Datos para Jubilación Ordinaria
    payload = {
        'fecha_nacimiento': '1962-03-12',
        'fecha_jubilacion_deseada': '2029-03-12',  # 67 años exactos (edad ordinaria)
        'sexo': 'F',
        'carencia_generica': 8820,  # días cotizados (24.16 años - suficiente para ordinaria)
        'carencia_especifica': 5400,  # días cotizados en últimos 15 años
        'base_reguladora': '1051.00',
        'tipo_jubilacion': 'ordinaria',
        'otras_rentas_anuales': '0'
    }

    print("=== DATOS DE LA SOLICITUD ===")
    print(f"Mujer nacida: {payload['fecha_nacimiento']}")
    print(f"Jubilación deseada: {payload['fecha_jubilacion_deseada']}")
    print(f"Días cotizados: {payload['carencia_generica']} ({payload['carencia_generica']/365:.2f} años)")
    print(f"Carencia específica: {payload['carencia_especifica']} días")
    print(f"Base reguladora: {payload['base_reguladora']}€")
    print(f"Tipo: {payload['tipo_jubilacion']}")
    print("✅ Cumple mínimo 15 años para jubilación ordinaria")
    print("✅ Jubilación a edad ordinaria: 67 años exactos")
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