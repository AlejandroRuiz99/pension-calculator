#!/usr/bin/env python3
"""
Script temporal para extraer datos de los PDFs de simulaciones de pensiones
y generar test cases automáticamente.
"""

import pdfplumber
import os
import json
import re
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any
from datetime import datetime

# Importar modelos centralizados del test_runner
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'tests'))
from test_runner import ResultadoEsperadoTest, TestCase

# Alias para compatibilidad
ResultadoEsperado = ResultadoEsperadoTest

@dataclass
class DatosExtraidos:
    """Datos extraídos de un PDF de simulación"""
    tipo_jubilacion: str
    archivo_origen: str
    datos_entrada: Dict[str, Any]
    resultado_esperado: Dict[str, Any]
    texto_completo: str

def buscar_pdfs_simulacion(directorio_base: str) -> List[str]:
    """Busca todos los PDFs de simulación (OPCIÓN X.pdf) en el directorio"""
    pdfs_encontrados = []
    base_path = Path(directorio_base)
    
    for pdf_file in base_path.rglob("OPCIÓN *.pdf"):
        pdfs_encontrados.append(str(pdf_file))
    
    return pdfs_encontrados

def determinar_tipo_jubilacion(ruta_archivo: str) -> str:
    """Determina el tipo de jubilación basándose en la ruta del archivo"""
    ruta = ruta_archivo.upper()
    
    if "\\JO " in ruta or "/JO " in ruta:
        return "ordinaria"
    elif "\\JAI " in ruta or "/JAI " in ruta:
        return "anticipada_involuntaria"
    elif "\\JAV " in ruta or "/JAV " in ruta:
        return "anticipada_voluntaria"
    elif "\\JD " in ruta or "/JD " in ruta:
        return "demorada"
    elif "\\JPARCIAL" in ruta or "/JPARCIAL" in ruta:
        return "parcial"
    else:
        return "desconocida"

def extraer_datos_pdf(ruta_pdf: str) -> Optional[DatosExtraidos]:
    """Extrae datos de entrada y resultado de un PDF de simulación"""
    try:
        with pdfplumber.open(ruta_pdf) as pdf:
            texto_completo = ""
            
            # Extraer texto de todas las páginas
            for pagina in pdf.pages:
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
            
            if not texto_completo.strip():
                print(f"No se pudo extraer texto de: {ruta_pdf}")
                return None
            
            tipo_jubilacion = determinar_tipo_jubilacion(ruta_pdf)
            
            # Extraer datos específicos
            datos_entrada = extraer_datos_entrada(texto_completo)
            resultado_esperado = extraer_resultado_esperado(texto_completo)
            
            return DatosExtraidos(
                tipo_jubilacion=tipo_jubilacion,
                archivo_origen=ruta_pdf,
                datos_entrada=datos_entrada,
                resultado_esperado=resultado_esperado,
                texto_completo=texto_completo
            )
            
    except Exception as e:
        print(f"Error procesando {ruta_pdf}: {e}")
        return None

def extraer_datos_entrada(texto: str) -> Dict[str, Any]:
    """Extrae los datos de entrada del texto del PDF"""
    datos = {}
    
    # Buscar fecha de nacimiento
    fecha_nac_match = re.search(r"(?:Fecha de?l? nacimiento|Nacimiento)[\s:]*(\d{1,2}/\d{1,2}/\d{4})", texto, re.IGNORECASE)
    if fecha_nac_match:
        datos["fecha_nacimiento"] = fecha_nac_match.group(1)
    
    # Buscar fecha de jubilación/solicitud
    fecha_jub_match = re.search(r"(?:Fecha de jubilación|Fecha de solicitud|Fecha efectos)[\s:]*(\d{1,2}/\d{1,2}/\d{4})", texto, re.IGNORECASE)
    if fecha_jub_match:
        datos["fecha_solicitud"] = fecha_jub_match.group(1)
    
    # Buscar base reguladora (varios formatos posibles)
    base_reg_patterns = [
        r"BASE REGULADORA:\s*(\d+[,.]?\d*)\s*€",
        r"Base reguladora[\s:]*(\d+[,.]?\d*)",
        r"BASE REGULADORA REFORMA 2023:\s*(\d+[,.]?\d*)\s*€"
    ]
    for pattern in base_reg_patterns:
        base_reg_match = re.search(pattern, texto, re.IGNORECASE)
        if base_reg_match:
            datos["base_reguladora"] = float(base_reg_match.group(1).replace(",", "."))
            break
    
    # Buscar años cotizados
    años_cotiz_match = re.search(r"(?:Años cotizados|Cotización)[\s:]*(\d+)\s*años", texto, re.IGNORECASE)
    if años_cotiz_match:
        datos["anos_cotizados"] = int(años_cotiz_match.group(1))
    
    # Buscar días cotizados
    dias_cotiz_match = re.search(r"(?:Días en situación de alta|Durante toda la vida laboral)[\s:]*(\d+)\s*días", texto, re.IGNORECASE)
    if dias_cotiz_match:
        datos["dias_cotizados"] = int(dias_cotiz_match.group(1))
    
    # Buscar edad en jubilación
    edad_match = re.search(r"Edad:\s*(\d+)\s*años\s*y\s*(\d+)\s*meses", texto, re.IGNORECASE)
    if edad_match:
        años = int(edad_match.group(1))
        meses = int(edad_match.group(2))
        datos["edad_jubilacion"] = años + (meses / 12.0)
    
    # Buscar carencia específica
    carencia_esp_match = re.search(r"Carencia especifica acredita:\s*(\d+)\s*días", texto, re.IGNORECASE)
    if carencia_esp_match:
        datos["carencia_especifica"] = int(carencia_esp_match.group(1))
    
    # Buscar carencia genérica
    carencia_gen_match = re.search(r"Días en situación de alta:\s*(\d+)\s*días", texto, re.IGNORECASE)
    if carencia_gen_match:
        datos["carencia_generica"] = int(carencia_gen_match.group(1))
    
    # Buscar otras rentas anuales
    otras_rentas_match = re.search(r"(?:Otras rentas|Ingresos adicionales)[\s:]*(\d+[,.]?\d*)", texto, re.IGNORECASE)
    if otras_rentas_match:
        datos["otras_rentas_anuales"] = float(otras_rentas_match.group(1).replace(",", "."))
    else:
        datos["otras_rentas_anuales"] = 0.0  # Por defecto
    
    return datos

def extraer_resultado_esperado(texto: str) -> Dict[str, Any]:
    """Extrae el resultado esperado del texto del PDF"""
    resultado = {}
    
    # Buscar pensión inicial
    pension_inicial_match = re.search(r"(?:Pensión inicial|Importe inicial|Cuantía inicial)[\s:]*(\d+[,.]?\d*)", texto, re.IGNORECASE)
    if pension_inicial_match:
        resultado["pension_inicial"] = float(pension_inicial_match.group(1).replace(",", "."))
    
    # Buscar pensión final
    pension_final_match = re.search(r"(?:Pensión final|Importe final|Cuantía final)[\s:]*(\d+[,.]?\d*)", texto, re.IGNORECASE)
    if pension_final_match:
        resultado["pension_final"] = float(pension_final_match.group(1).replace(",", "."))
    
    # Buscar porcentaje aplicado
    porcentaje_match = re.search(r"(?:Porcentaje|%)[\s:]*(\d+[,.]?\d*)%?", texto, re.IGNORECASE)
    if porcentaje_match:
        resultado["porcentaje"] = float(porcentaje_match.group(1).replace(",", "."))
    
    # Buscar complemento a mínimos
    complemento_match = re.search(r"(?:Complemento mínimo|Mínimo)[\s:]*(\d+[,.]?\d*)", texto, re.IGNORECASE)
    if complemento_match:
        resultado["complemento_minimos"] = float(complemento_match.group(1).replace(",", "."))
    
    return resultado

def generar_test_case(datos: DatosExtraidos, id_caso: str) -> Dict[str, Any]:
    """Genera un test case a partir de los datos extraídos"""
    
    # Crear solicitud base
    solicitud = {
        "tipo_jubilacion": datos.tipo_jubilacion,
        "fecha_nacimiento": datos.datos_entrada.get("fecha_nacimiento", "01/01/1960"),
        "fecha_solicitud": datos.datos_entrada.get("fecha_solicitud", "01/01/2025"),
        "anos_cotizados": datos.datos_entrada.get("anos_cotizados", 35),
        "base_reguladora": datos.datos_entrada.get("base_reguladora", 2000.0),
        "otras_rentas_anuales": datos.datos_entrada.get("otras_rentas_anuales", 0.0)
    }
    
    # Agregar datos específicos según el tipo
    if datos.tipo_jubilacion == "anticipada_involuntaria":
        solicitud["datos_anticipada_involuntaria"] = {
            "causa_cese": "despido_improcedente",
            "meses_inscrito_desempleo": 6,
            "indemnizacion_recibida": False
        }
    elif datos.tipo_jubilacion == "anticipada_voluntaria":
        solicitud["datos_anticipada_voluntaria"] = {
            "penalizacion_aplicable": True
        }
    elif datos.tipo_jubilacion == "demorada":
        solicitud["datos_demorada"] = {
            "meses_retraso": 12
        }
    elif datos.tipo_jubilacion == "parcial":
        solicitud["datos_parcial"] = {
            "porcentaje_jornada": 50.0,
            "salario_compatible": 1000.0
        }
    
    # Crear resultado esperado
    resultado_esperado = {
        "pension_inicial": datos.resultado_esperado.get("pension_inicial", 0.0),
        "pension_final": datos.resultado_esperado.get("pension_final", 0.0),
        "porcentaje_aplicado": datos.resultado_esperado.get("porcentaje", 100.0),
        "complemento_minimos": datos.resultado_esperado.get("complemento_minimos", 0.0),
        "reglas_aplicadas": []
    }
    
    return {
        "id": id_caso,
        "descripcion": f"Caso extraído de {os.path.basename(datos.archivo_origen)}",
        "solicitud": solicitud,
        "resultado_esperado": resultado_esperado
    }

def clasificar_pdfs_por_tipo(pdfs):
    """Clasifica los PDFs por tipo de jubilación"""
    tipos = {
        'ordinaria': [],
        'anticipada_involuntaria': [],
        'anticipada_voluntaria': [],
        'demorada': [],
        'parcial': [],
        'desconocida': []
    }
    
    for pdf in pdfs:
        tipo = determinar_tipo_jubilacion(pdf)
        tipos[tipo].append(pdf)
    
    return tipos

def procesar_todos_los_pdfs():
    """Procesa todos los PDFs y genera test cases"""
    directorio_casos = "ejemplos/CASOS JUBILACIONES"
    
    if not os.path.exists(directorio_casos):
        print(f"No se encontró el directorio: {directorio_casos}")
        return
    
    pdfs = buscar_pdfs_simulacion(directorio_casos)
    print(f"Encontrados {len(pdfs)} PDFs de simulación")
    
    # Clasificar por tipo
    pdfs_por_tipo = clasificar_pdfs_por_tipo(pdfs)
    
    print("\nDistribución por tipos:")
    for tipo, lista_pdfs in pdfs_por_tipo.items():
        print(f"  {tipo}: {len(lista_pdfs)} PDFs")
    
    test_cases_generados = []
    casos_procesados = 0
    
    # Procesar algunos casos de cada tipo (máximo 5 por tipo)
    for tipo, lista_pdfs in pdfs_por_tipo.items():
        if not lista_pdfs or tipo == 'desconocida':
            continue
            
        print(f"\n--- Procesando tipo: {tipo.upper()} ---")
        casos_por_tipo = min(5, len(lista_pdfs))
        
        for i, pdf_path in enumerate(lista_pdfs[:casos_por_tipo]):
            print(f"Procesando {tipo} ({i+1}/{casos_por_tipo}): {os.path.basename(pdf_path)}")
            
            datos_extraidos = extraer_datos_pdf(pdf_path)
            if datos_extraidos:
                casos_procesados += 1
                id_caso = f"PDF_{casos_procesados:03d}_{datos_extraidos.tipo_jubilacion}"
                test_case = generar_test_case(datos_extraidos, id_caso)
                test_cases_generados.append(test_case)
                
                # Mostrar resumen
                print(f"  - Datos entrada: {len(datos_extraidos.datos_entrada)} campos")
                print(f"  - Resultado: {len(datos_extraidos.resultado_esperado)} campos")
                
                # Guardar texto extraído para depuración
                with open(f"debug_texto_{casos_procesados:03d}_{tipo}.txt", "w", encoding="utf-8") as f:
                    f.write(f"ARCHIVO: {pdf_path}\n")
                    f.write(f"TIPO: {datos_extraidos.tipo_jubilacion}\n")
                    f.write("="*50 + "\n")
                    f.write(datos_extraidos.texto_completo)
            else:
                print(f"  - ERROR: No se pudieron extraer datos")
    
    # Agregar los nuevos test cases al archivo existente
    if test_cases_generados:
        agregar_test_cases_al_archivo(test_cases_generados)
        print(f"\nGenerados {len(test_cases_generados)} test cases nuevos de {len(set(tc['solicitud']['tipo_jubilacion'] for tc in test_cases_generados))} tipos diferentes")
    else:
        print("No se pudieron generar test cases")

def agregar_test_cases_al_archivo(nuevos_casos: List[Dict[str, Any]]):
    """Agrega los nuevos test cases al archivo existente"""
    archivo_test_cases = "ejemplos/test_cases.py"
    
    # Leer archivo existente
    try:
        with open(archivo_test_cases, "r", encoding="utf-8") as f:
            contenido_actual = f.read()
    except FileNotFoundError:
        contenido_actual = ""
    
    # Generar código para los nuevos casos
    codigo_nuevos_casos = "\n# Test cases extraídos de PDFs\n"
    
    for caso in nuevos_casos:
        codigo_nuevos_casos += f"""
TestCase(
    id="{caso['id']}",
    descripcion="{caso['descripcion']}",
    solicitud={json.dumps(caso['solicitud'], indent=8, ensure_ascii=False)},
    resultado_esperado=ResultadoEsperado(
        pension_inicial={caso['resultado_esperado']['pension_inicial']},
        pension_final={caso['resultado_esperado']['pension_final']},
        porcentaje_aplicado={caso['resultado_esperado']['porcentaje_aplicado']},
        complemento_minimos={caso['resultado_esperado']['complemento_minimos']},
        reglas_aplicadas={caso['resultado_esperado']['reglas_aplicadas']}
    )
),"""
    
    # Encontrar donde insertar los nuevos casos
    if "TEST_CASES = [" in contenido_actual:
        # Insertar antes del cierre de la lista
        posicion_cierre = contenido_actual.rfind("]")
        if contenido_actual[posicion_cierre-1] != "[":  # Si ya hay casos
            codigo_nuevos_casos = "," + codigo_nuevos_casos
        
        nuevo_contenido = (contenido_actual[:posicion_cierre] + 
                          codigo_nuevos_casos + "\n" + 
                          contenido_actual[posicion_cierre:])
    else:
        # Archivo no existe o está vacío, crear estructura completa
        nuevo_contenido = f'''from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class ResultadoEsperado:
    pension_inicial: float
    pension_final: float
    porcentaje_aplicado: float
    complemento_minimos: float
    reglas_aplicadas: List[str]

@dataclass  
class TestCase:
    id: str
    descripcion: str
    solicitud: Dict[str, Any]
    resultado_esperado: ResultadoEsperado

TEST_CASES = [{codigo_nuevos_casos}
]'''
    
    # Escribir archivo actualizado
    with open(archivo_test_cases, "w", encoding="utf-8") as f:
        f.write(nuevo_contenido)

if __name__ == "__main__":
    print("Extrayendo datos de PDFs de simulaciones...")
    procesar_todos_los_pdfs() 