"""PRO-002: réplica de la medición oficial de pobreza e indigencia (INDEC)."""
import argparse
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"

ap = argparse.ArgumentParser()
ap.add_argument("--descargar", action="store_true")
args = ap.parse_args()

pasos = (["descargar.py"] if args.descargar else []) + [
    "canastas.py", "pobreza.py", "pobreza.py --canasta rezago", "validar.py", "metodo_brasil.py", "brasil_metodo_indec.py", "metodo_europeo.py", "web_data.py"]
for p in pasos:
    print(f"\n=== {p}")
    script, *extra = p.split()
    subprocess.run([sys.executable, str(SRC / script), *extra], check=True)
