"""Re-run the whole analysis in order. Usage: python analysis/run_all.py"""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
for script in sorted(HERE.glob("0*.py")):
    print(f"\n===== {script.name} =====")
    runpy.run_path(str(script), run_name="__main__")
