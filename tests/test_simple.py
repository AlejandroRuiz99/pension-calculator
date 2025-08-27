#!/usr/bin/env python3
"""
🧪 TEST SIMPLE - EJECUCIÓN DE UN SOLO CASO (desde JSON)
=======================================================

Lee un test case desde un archivo JSON editable por el usuario y muestra
claramente la entrada enviada y la respuesta de la API.
"""

import argparse
import json
from typing import Any, Dict
from pathlib import Path
from test_runner import ClienteAPI, Logger, Config


def main():
    parser = argparse.ArgumentParser(description="Ejecutar un test simple contra la API desde JSON")
    parser.add_argument("--case", default="tests/test_simple_case.json", help="Ruta al JSON del test case")
    parser.add_argument("--url", default=Config.API_BASE_URL, help="URL base de la API")
    args = parser.parse_args()

    Config.API_BASE_URL = args.url

    case_path = Path(args.case)
    if not case_path.exists():
        Logger.error(f"No se encontró el archivo de test: {case_path}")
        print("Crea el archivo con el formato de ejemplo en tests/test_simple_case.json")
        return

    with open(case_path, "r", encoding="utf-8") as f:
        contenido = json.load(f)

    # Permite estructura {"entrada": {...}} o el payload directamente {...}
    entrada: Dict[str, Any] = contenido.get("entrada", contenido)

    Logger.titulo("🧪 TEST SIMPLE")
    Logger.subtitulo("Entrada enviada")
    print(json.dumps(entrada, indent=2, ensure_ascii=False))

    cliente = ClienteAPI(Config.API_BASE_URL)
    ok, respuesta, error = cliente.simular_pension(entrada)

    if not ok:
        Logger.error(f"Error de API: {error}")
        return

    Logger.subtitulo("Respuesta completa")
    print(json.dumps(respuesta, indent=2, ensure_ascii=False))

    calculo = respuesta.get("calculo")
    if calculo:
        Logger.subtitulo("Resumen")
        print(json.dumps({
            "pension_final": calculo.get("pension_final"),
            "porcentaje_anos_cotizados": calculo.get("porcentaje_anos_cotizados"),
            "porcentaje_anticipacion_demora": calculo.get("porcentaje_anticipacion_demora"),
            "pension_antes_topes": calculo.get("pension_antes_topes"),
            "pension_minima_aplicable": calculo.get("pension_minima_aplicable"),
            "pension_maxima_aplicable": calculo.get("pension_maxima_aplicable"),
        }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()


