from pathlib import Path
from urllib.request import urlretrieve
import zipfile

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ZIP = RAW / "online_retail_ii.zip"

def main():
    if not ZIP.exists():
        print("Downloading UCI Online Retail II (~43.5 MB)...")
        urlretrieve(URL, ZIP)
    with zipfile.ZipFile(ZIP) as zf:
        xlsx = [n for n in zf.namelist() if n.lower().endswith(".xlsx")]
        if not xlsx:
            raise RuntimeError("No XLSX workbook found in UCI archive.")
        for name in xlsx:
            target = RAW / Path(name).name
            if not target.exists():
                target.write_bytes(zf.read(name))
            print(f"Extracted: {target}")
if __name__ == "__main__":
    main()
