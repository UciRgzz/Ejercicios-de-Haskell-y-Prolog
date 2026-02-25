"""
llamador.py
Paso 3: Llama al ejecutable de Haskell desde Python,
        lee el JSON resultante y muestra el análisis.

Para compilar el ejecutable primero:
    ghc analizador.hs -o analizador

Luego ejecutar este script:
    python llamador.py
"""

import subprocess
import json
import os
import sys

EJECUTABLE = "./analizador"   # En Windows: "analizador.exe"
JSON_SALIDA = "resultado.json"


def compilar_si_es_necesario():
    """Compila el ejecutable de Haskell si no existe."""
    exe = "analizador.exe" if sys.platform == "win32" else "analizador"
    if not os.path.exists(exe):
        print("[*] Compilando analizador.hs con GHC...")
        resultado = subprocess.run(
            ["ghc", "analizador.hs", "-o", "analizador"],
            capture_output=True, text=True
        )
        if resultado.returncode != 0:
            print("Error al compilar:")
            print(resultado.stderr)
            sys.exit(1)
        print("[*] Compilacion exitosa.\n")
    return exe


def ejecutar_analizador(exe):
    """Ejecuta el binario de Haskell."""
    print("[*] Ejecutando el analizador Haskell...")
    resultado = subprocess.run(
        [exe if sys.platform != "win32" else exe],
        capture_output=True, text=True
    )
    if resultado.returncode != 0:
        print("Error al ejecutar el analizador:")
        print(resultado.stderr)
        sys.exit(1)
    print(resultado.stdout)


def leer_json():
    """Lee el JSON generado por Haskell y muestra un resumen."""
    if not os.path.exists(JSON_SALIDA):
        print(f"No se encontro '{JSON_SALIDA}'. Asegurate de que Haskell lo genero.")
        return

    with open(JSON_SALIDA, "r") as f:
        data = json.load(f)

    print("=" * 45)
    print("  REPORTE FINAL DESDE PYTHON")
    print("=" * 45)
    print(f"  Total de peticiones : {data['total']}")
    print(f"  Errores (404/500)   : {data['errores']}")
    print(f"  IPs unicas          : {len(data['ips_unicas'])}")
    print("  Lista de IPs:")
    for ip in data["ips_unicas"]:
        print(f"    - {ip}")
    print("=" * 45)


if __name__ == "__main__":
    # Cambia al directorio del script para rutas relativas
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    exe = compilar_si_es_necesario()
    ejecutar_analizador(exe)
    leer_json()
