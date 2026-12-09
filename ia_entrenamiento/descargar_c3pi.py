"""CU45: descarga fotos de pastillas genéricas comunes en Bolivia desde C3PI (NLM, dominio público).
Solo fotos tipo 'C3PI_Test' (tomadas en condiciones reales) y nombres de un solo principio activo."""
import io, random, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
BASE = "https://data.lhncbc.nlm.nih.gov/public/Pills/"
GENERICOS = {"paracetamol": "ACETAMINOPHEN", "ibuprofeno": "IBUPROFEN", "amoxicilina": "AMOXICILLIN",
             "omeprazol": "OMEPRAZOLE", "metformina": "METFORMIN", "losartan": "LOSARTAN", "enalapril": "ENALAPRIL"}
indice, destino, n = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
filas = [l.rstrip("\n").split("|") for l in indice.open(errors="ignore")]
tareas = []
for carpeta, gen in GENERICOS.items():
    sel = [f for f in filas if len(f) == 5 and f[3] == "C3PI_Test" and f[2].upper().endswith(".JPG")
           and f[4].upper().startswith(gen) and "/" not in f[4] and " AND " not in f[4].upper()]
    random.Random(42).shuffle(sel)
    (destino / carpeta).mkdir(parents=True, exist_ok=True)
    tareas += [(carpeta, f[2]) for f in sel[:n]]
def bajar(t):
    carpeta, ruta = t
    out = destino / carpeta / (Path(ruta).stem.replace("!", "_") + ".jpg")
    if out.exists(): return 1
    try:
        img = Image.open(io.BytesIO(urllib.request.urlopen(BASE + urllib.parse.quote(ruta), timeout=60).read())).convert("RGB")
        img.thumbnail((512, 512)); img.save(out, quality=90); return 1
    except Exception: return 0
import urllib.parse
with ThreadPoolExecutor(8) as ex: ok = sum(ex.map(bajar, tareas))
print("descargadas", ok, "de", len(tareas)); [print(c, len(list((destino / c).glob("*.jpg")))) for c in GENERICOS]
