from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INPUT_DATA = DATA / "input_data.xlsx"
OUT_CALC = ROOT / "outputs" / "calc"
OUT_FIG = ROOT / "outputs" / "figures"

OUT_CALC.mkdir(parents=True, exist_ok=True)
OUT_FIG.mkdir(parents=True, exist_ok=True)
