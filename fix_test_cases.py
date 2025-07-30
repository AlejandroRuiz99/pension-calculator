#!/usr/bin/env python3
"""
Script para limpiar el archivo test_cases.py eliminando referencias a indemnizacion_recibida
"""

import re

def limpiar_test_cases():
    archivo = "ejemplos/test_cases.py"
    
    # Leer archivo
    with open(archivo, "r", encoding="utf-8") as f:
        contenido = f.read()
    
    # Eliminar líneas de indemnizacion_recibida
    contenido = re.sub(r',\s*"indemnizacion_recibida":\s*false?\s*', '', contenido)
    contenido = re.sub(r'"indemnizacion_recibida":\s*false?,?\s*', '', contenido)
    
    # Cambiar false por False en otros casos si existen
    contenido = contenido.replace('false', 'False')
    contenido = contenido.replace('true', 'True')
    
    # Limpiar comas extras antes de }
    contenido = re.sub(r',(\s*}\s*)', r'\1', contenido)
    
    # Escribir archivo limpio
    with open(archivo, "w", encoding="utf-8") as f:
        f.write(contenido)
    
    print("Archivo test_cases.py limpiado")

if __name__ == "__main__":
    limpiar_test_cases() 