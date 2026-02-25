"""
diagnostico.py
Frontend Python para el Sistema Experto Medico en Prolog.

Arquitectura:
  - Python : maneja la UI, entrada de sintomas y TTS (Text-To-Speech)
  - Prolog : actua como motor de inferencia (experto.pl)

Requisitos:
  - SWI-Prolog instalado (comando: swipl)
  - pyttsx3 para TTS:  pip install pyttsx3   (opcional)
"""

import subprocess
import os
import sys
import tempfile

# ── TTS (Text-To-Speech) ────────────────────────────────────────
try:
    import pyttsx3
    _engine = pyttsx3.init()
    TTS_DISPONIBLE = True
except Exception:
    TTS_DISPONIBLE = False


def hablar(texto: str) -> None:
    """Pronuncia el texto si TTS esta disponible, sino lo imprime."""
    if TTS_DISPONIBLE:
        _engine.say(texto)
        _engine.runAndWait()
    else:
        print(f"[TTS] {texto}")


# ── Sintomas disponibles ─────────────────────────────────────────
SINTOMAS = [
    "fiebre",
    "tos",
    "dolor_cabeza",
    "cuerpo_cortado",
    "estornudos",
    "picazon_ojos",
    "congestion_nasal",
    "garganta_irritada",
    "perdida_olfato",
    "dificultad_respirar",
]


def mostrar_menu_sintomas() -> list[str]:
    """Muestra el menu de sintomas y retorna los seleccionados."""
    print("\n" + "=" * 50)
    print("  SISTEMA EXPERTO DE DIAGNOSTICO MEDICO")
    print("  Universidad de Montemorelos")
    print("=" * 50)
    print("\nSintomas disponibles:\n")
    for i, s in enumerate(SINTOMAS, 1):
        print(f"  {i:2}. {s.replace('_', ' ')}")

    print("\nIngrese los numeros de sus sintomas separados por coma")
    print("Ejemplo: 1,2,5")
    entrada = input("\n> ").strip()

    seleccionados = []
    for parte in entrada.split(","):
        parte = parte.strip()
        if parte.isdigit():
            idx = int(parte) - 1
            if 0 <= idx < len(SINTOMAS):
                seleccionados.append(SINTOMAS[idx])

    return seleccionados


# ── Consulta a Prolog ────────────────────────────────────────────
PROLOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "experto.pl")

# Ruta al ejecutable de SWI-Prolog (busca en PATH o en la instalacion por defecto de Windows)
def encontrar_swipl() -> str:
    import shutil
    exe = shutil.which("swipl")
    if exe:
        return exe
    ruta_windows = r"C:\Program Files\swipl\bin\swipl.exe"
    if os.path.exists(ruta_windows):
        return ruta_windows
    return "swipl"  # fallback: dejara que el SO lo intente


def construir_consulta_prolog(sintomas: list[str]) -> str:
    """Genera el script Prolog temporal que afirma los sintomas y consulta."""
    afirmaciones = "\n".join(
        f":- assert(tiene_sintoma({s}))." for s in sintomas
    )
    return f""":- consult('{PROLOG_FILE.replace(chr(92), "/")}').

{afirmaciones}

:- (   diagnostico(Enfermedad, Medicamento)
   ->  format("ENFERMEDAD:~w|MEDICAMENTO:~w~n", [Enfermedad, Medicamento])
   ;   write("SIN_DIAGNOSTICO")
   ), halt.
"""


def consultar_prolog(sintomas: list[str]) -> tuple[str, str] | None:
    """
    Ejecuta SWI-Prolog con los sintomas y devuelve (enfermedad, medicamento)
    o None si no hay diagnostico.
    """
    script = construir_consulta_prolog(sintomas)

    # Archivo temporal para la consulta
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".pl", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(script)
        tmp_path = tmp.name

    swipl = encontrar_swipl()
    try:
        resultado = subprocess.run(
            [swipl, "-f", tmp_path],
            capture_output=True,
            text=True,
            timeout=10,
        )
        salida = resultado.stdout.strip()
    except FileNotFoundError:
        print("\n[ERROR] SWI-Prolog no encontrado.")
        print("  Instala SWI-Prolog desde https://www.swi-prolog.org/")
        sys.exit(1)
    except subprocess.TimeoutExpired:
        print("\n[ERROR] Tiempo de espera agotado al consultar Prolog.")
        return None
    finally:
        os.unlink(tmp_path)

    if "ENFERMEDAD:" in salida:
        partes = salida.split("|")
        enfermedad  = partes[0].replace("ENFERMEDAD:", "").strip()
        medicamento = partes[1].replace("MEDICAMENTO:", "").strip() if len(partes) > 1 else "Desconocido"
        return enfermedad, medicamento
    return None


# ── Main ─────────────────────────────────────────────────────────
def main():
    sintomas = mostrar_menu_sintomas()

    if not sintomas:
        print("\nNo se ingresaron sintomas validos. Saliendo.")
        return

    nombres_legibles = ", ".join(s.replace("_", " ") for s in sintomas)
    print(f"\nSintomas registrados: {nombres_legibles}")
    print("Consultando motor de inferencia Prolog...\n")

    diagnostico = consultar_prolog(sintomas)

    print("=" * 50)
    if diagnostico:
        enfermedad, medicamento = diagnostico
        mensaje = (
            f"Diagnostico: {enfermedad.replace('_', ' ')}. "
            f"Medicamento recomendado: {medicamento}."
        )
        print(f"  {mensaje}")
        hablar(mensaje)
    else:
        mensaje = (
            "No se encontro un diagnostico claro con los sintomas indicados. "
            "Se recomienda consultar a un medico."
        )
        print(f"  {mensaje}")
        hablar(mensaje)
    print("=" * 50)


if __name__ == "__main__":
    main()
