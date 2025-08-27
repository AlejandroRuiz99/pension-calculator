#!/usr/bin/env python3
"""
🧪 TEST DE DESPLIEGUE HEROKU
==========================

Script para verificar que la API está lista para desplegar en Heroku.
"""

import sys
import os
import requests
import json
from datetime import date

sys.path.append('.')

def test_local_api():
    """Test de la API en local antes del despliegue"""
    
    print("🧪 Testing API local para verificar readiness de Heroku...")
    print("=" * 60)
    
    # Test 1: Importación
    try:
        from main import app
        print("✅ 1. Importación de módulos: OK")
    except Exception as e:
        print(f"❌ 1. Error en importación: {e}")
        return False
    
    # Test 2: Variables de entorno
    try:
        port = int(os.getenv("PORT", 8000))
        environment = os.getenv("ENVIRONMENT", "development")
        debug = os.getenv("DEBUG", "true").lower() == "true"
        
        print(f"✅ 2. Variables de entorno: PORT={port}, ENV={environment}, DEBUG={debug}")
    except Exception as e:
        print(f"❌ 2. Error en variables de entorno: {e}")
        return False
    
    # Test 3: Endpoints configurados
    try:
        endpoint_count = len([r for r in app.routes if hasattr(r, 'methods')])
        print(f"✅ 3. Endpoints configurados: {endpoint_count} rutas disponibles")
    except Exception as e:
        print(f"❌ 3. Error en configuración de endpoints: {e}")
        return False
    
    # Test 4: Documentación OpenAPI
    try:
        openapi_schema = app.openapi()
        paths_count = len(openapi_schema.get('paths', {}))
        print(f"✅ 4. Schema OpenAPI: {paths_count} paths documentados")
        print(f"   📖 Swagger UI disponible en: /docs")
        print(f"   📖 ReDoc disponible en: /redoc")
    except Exception as e:
        print(f"❌ 4. Error en schema OpenAPI: {e}")
        return False
    
    # Test 5: Modelos Pydantic
    try:
        from models.pension_models import SolicitudPension, TipoJubilacion
        
        # Test de creación de solicitud
        solicitud = SolicitudPension(
            fecha_nacimiento=date(1965, 3, 1),
            fecha_jubilacion_deseada=date(2028, 3, 1),
            sexo="M",
            carencia_generica=17921,
            carencia_especifica=5480,
            base_reguladora=1853.87,
            tipo_jubilacion=TipoJubilacion.ANTICIPADA_VOLUNTARIA,
            otras_rentas_anuales=0
        )
        print("✅ 5. Modelos Pydantic: Validación correcta")
    except Exception as e:
        print(f"❌ 5. Error en modelos Pydantic: {e}")
        return False
    
    # Test 6: Motor de cálculo
    try:
        from engine.pension_rules import PensionRulesEngine
        engine = PensionRulesEngine()
        resultado = engine.simular_pension(solicitud)
        
        if resultado.validacion.es_valido:
            print(f"✅ 6. Motor de cálculo: Simulación exitosa (€{resultado.calculo.pension_final})")
        else:
            print(f"⚠️ 6. Motor de cálculo: Validación falló (esperado en algunos casos)")
    except Exception as e:
        print(f"❌ 6. Error en motor de cálculo: {e}")
        return False
    
    # Test 7: Archivos Heroku
    heroku_files = [
        ("Procfile", "web: uvicorn main:app"),
        ("runtime.txt", "python-3.9"),
        ("requirements.txt", "fastapi"),
        ("app.json", "name")
    ]
    
    missing_files = []
    for filename, expected_content in heroku_files:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                if expected_content in content:
                    continue
                else:
                    missing_files.append(f"{filename} (contenido incorrecto)")
        else:
            missing_files.append(filename)
    
    if not missing_files:
        print("✅ 7. Archivos Heroku: Todos presentes y correctos")
    else:
        print(f"❌ 7. Archivos Heroku faltantes: {missing_files}")
        return False
    
    print("\n🎉 ¡API lista para desplegar en Heroku!")
    print("\n📋 Próximos pasos:")
    print("   1. git add .")
    print("   2. git commit -m 'Ready for Heroku deployment'")
    print("   3. heroku create tu-app-name")
    print("   4. git push heroku main")
    print("   5. heroku open")
    
    return True

def test_heroku_api(app_url):
    """Test de la API ya desplegada en Heroku"""
    
    print(f"🌐 Testing API en Heroku: {app_url}")
    print("=" * 60)
    
    try:
        # Test health check
        response = requests.get(f"{app_url}/health", timeout=10)
        if response.status_code == 200:
            print("✅ Health check: OK")
        else:
            print(f"❌ Health check: {response.status_code}")
            return False
        
        # Test root endpoint
        response = requests.get(f"{app_url}/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Root endpoint: {data.get('mensaje', 'OK')}")
        else:
            print(f"❌ Root endpoint: {response.status_code}")
            return False
        
        # Test documentación
        response = requests.get(f"{app_url}/docs", timeout=10)
        if response.status_code == 200:
            print("✅ Swagger UI: Disponible")
        else:
            print(f"❌ Swagger UI: {response.status_code}")
        
        # Test simulación
        test_data = {
            "fecha_nacimiento": "1965-03-01",
            "fecha_jubilacion_deseada": "2028-03-01",
            "sexo": "M",
            "carencia_generica": 17921,
            "carencia_especifica": 5480,
            "base_reguladora": 1853.87,
            "tipo_jubilacion": "anticipada_voluntaria",
            "otras_rentas_anuales": 0
        }
        
        response = requests.post(
            f"{app_url}/simular-pension",
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('validacion', {}).get('es_valido'):
                pension = result.get('calculo', {}).get('pension_final', 0)
                print(f"✅ Simulación: Exitosa (€{pension})")
            else:
                print("⚠️ Simulación: Validación falló (puede ser esperado)")
        else:
            print(f"❌ Simulación: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
            return False
        
        print(f"\n🎉 ¡API en Heroku funcionando correctamente!")
        print(f"📖 Documentación: {app_url}/docs")
        
        return True
        
    except requests.RequestException as e:
        print(f"❌ Error de conexión: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Test de API en Heroku
        app_url = sys.argv[1].rstrip('/')
        test_heroku_api(app_url)
    else:
        # Test local
        test_local_api()
