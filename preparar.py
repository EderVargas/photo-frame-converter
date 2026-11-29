"""Prepara una carpeta para el marco digital: fotos y videos.

Las fotos las convierte este proyecto. Los videos los prepara marco.py,
en el proyecto de al lado (voltearVideos). Los dos tienen que seguir
viviendo como carpetas hermanas.

Los archivos sueltos de la carpeta de entrada se procesan. Las subcarpetas
no. Los originales no se modifican. En la salida quedan JPG y MP4 juntos,
listos para copiar a la USB.
"""

import os
import subprocess
import sys
from pathlib import Path

from PIL import UnidentifiedImageError

from convertir import EXTENSIONES, convertir_imagen

RAIZ = Path(__file__).resolve().parent
PROYECTO_VIDEOS = RAIZ.parent / "voltearVideos"
PYTHON_VIDEOS = PROYECTO_VIDEOS / ".venv" / "Scripts" / "python.exe"
SCRIPT_VIDEOS = PROYECTO_VIDEOS / "marco.py"

# Tiene que coincidir con EXTENSIONES de voltearVideos/marco.py.
EXTENSIONES_VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".3gp"}


def _archivos(carpeta: Path) -> tuple[list[str], list[str]]:
    fotos: list[str] = []
    videos: list[str] = []
    for nombre in sorted(os.listdir(carpeta)):
        ruta = carpeta / nombre
        if not ruta.is_file():
            continue
        extension = ruta.suffix.lower()
        if extension in EXTENSIONES:
            fotos.append(nombre)
        elif extension in EXTENSIONES_VIDEO:
            videos.append(nombre)
    return fotos, videos


def _convertir_fotos(entrada: Path, salida: Path, fotos: list[str]) -> int:
    if not fotos:
        print("No hay fotos en la carpeta.")
        return 0

    print(f"\nFotos: {len(fotos)} desde '{entrada}'\n")
    errores = 0
    for nombre in fotos:
        destino = salida / f"{Path(nombre).stem}.jpg"
        try:
            convertir_imagen(str(entrada / nombre), str(destino))
            print(f"  [OK] {nombre}")
        except UnidentifiedImageError:
            print(f"  [ERROR] {nombre} — imagen corrupta o formato no reconocido")
            errores += 1
        except Exception as exc:
            print(f"  [ERROR] {nombre} — {exc}")
            errores += 1

    print(f"\n  Fotos convertidas : {len(fotos) - errores}")
    print(f"  Fotos con error   : {errores}")
    return errores


def _preparar_videos(entrada: Path, salida: Path, cantidad: int) -> int:
    if cantidad == 0:
        print("\nNo hay videos en la carpeta.")
        return 0

    print(f"\nVideos: {cantidad}. Los prepara {SCRIPT_VIDEOS}\n")
    if not PROYECTO_VIDEOS.is_dir() or not SCRIPT_VIDEOS.is_file():
        print("[ERROR] No esta el proyecto de videos al lado de este.")
        print(f"        Esperado: {PROYECTO_VIDEOS}")
        print("        Los dos proyectos tienen que seguir como carpetas hermanas.")
        return 1
    if not PYTHON_VIDEOS.is_file():
        print("[ERROR] Falta el entorno de voltearVideos.")
        print("        Desde esa carpeta, una sola vez:")
        print("          py -3 -m venv .venv")
        print("          .venv\\Scripts\\python -m pip install -r requirements.txt")
        return 1

    resultado = subprocess.run(
        [str(PYTHON_VIDEOS), str(SCRIPT_VIDEOS), str(entrada), str(salida)],
        check=False,
    )
    return resultado.returncode


def main() -> None:
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except (AttributeError, OSError):
        pass

    entrada = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (RAIZ / "imagenes").resolve()
    salida = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else (RAIZ / "convertidas").resolve()

    if len(sys.argv) > 3:
        sys.exit("Uso: preparar.py [carpeta_entrada] [carpeta_salida]")
    if not entrada.is_dir():
        sys.exit(f"[ERROR] La carpeta de entrada no existe: {entrada}")
    if entrada == salida:
        sys.exit("[ERROR] La carpeta de entrada y la de salida tienen que ser distintas.")

    salida.mkdir(parents=True, exist_ok=True)
    fotos, videos = _archivos(entrada)

    print("Marco digital. Fotos en este proyecto, videos en voltearVideos.")
    print(f"  Entrada : {entrada}")
    print(f"  Salida  : {salida}")

    if not fotos and not videos:
        print("\nNo hay fotos ni videos sueltos en esa carpeta.")
        print("Las subcarpetas no se recorren. Los archivos tienen que estar en la carpeta misma.")
        return

    errores_fotos = _convertir_fotos(entrada, salida, fotos)
    codigo_videos = _preparar_videos(entrada, salida, len(videos))

    if errores_fotos or codigo_videos:
        print(f"\nQuedaron errores. Lo que si se pudo preparar esta en: {salida}")
        sys.exit(1)

    print(f"\nListo para copiar al marco: {salida}")


if __name__ == "__main__":
    main()
