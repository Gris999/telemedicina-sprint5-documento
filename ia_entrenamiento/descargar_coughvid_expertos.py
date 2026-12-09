"""Descarga de COUGHVID solo las grabaciones con etiquetas de expertos (≈2.800 de 27.000),
leyendo el .zip remoto por partes (HTTP Range) en vez de bajar 1,3 GB completos."""
import csv, io, json, pickle, struct, sys, time, zlib
import requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from remotezip import RemoteZip

URL = "https://zenodo.org/records/4048312/files/public_dataset.zip?download=1"
destino = Path(sys.argv[1]); destino.mkdir(parents=True, exist_ok=True)
cache = destino.parent / "indice_zip.pkl"
if cache.exists():
    info, filas = pickle.loads(cache.read_bytes())
else:
    with RemoteZip(URL) as z:
        info = {i.filename: i for i in z.infolist()}
        filas = list(csv.DictReader(io.StringIO(z.read("public_dataset/metadata_compiled.csv").decode())))
    cache.write_bytes(pickle.dumps((info, filas)))
nombres = set(info)
sel = []
for f in filas:
    expertos = {}
    for k in range(1, 5):
        d = {c: f.get(f"{c}_{k}", "") for c in ("cough_type", "diagnosis", "quality", "severity")}
        if any(d.values()):
            expertos[f"expert_labels_{k}"] = d
    if expertos and float(f.get("cough_detected") or 0) >= 0.8:
        audio = next((f"public_dataset/{f['uuid']}{e}" for e in (".webm", ".ogg", ".wav") if f"public_dataset/{f['uuid']}{e}" in nombres), None)
        if audio:
            sel.append((f["uuid"], audio, {"cough_detected": f["cough_detected"], "status": f.get("status"), **expertos}))
print("A descargar:", len(sel), flush=True)

def leer_rango(a, b):
    for espera in (0, 5, 15, 30, 60, 120):
        time.sleep(espera)
        r = requests.get(URL, headers={"Range": f"bytes={a}-{b}"}, timeout=120)
        if r.status_code == 429:
            time.sleep(int(r.headers.get("Retry-After", "30")))
            continue
        r.raise_for_status()
        return r.content
    raise IOError("limite de peticiones")


def bajar(item):
    uuid, audio, meta = item
    out = destino / Path(audio).name
    if not out.exists():
        i = info[audio]
        try:
            h = leer_rango(i.header_offset, i.header_offset + 30 + 400 + i.compress_size)
            n, e = struct.unpack("<HH", h[26:30])
            datos = h[30 + n + e: 30 + n + e + i.compress_size]
            if len(datos) != i.compress_size:
                return 0
            out.write_bytes(zlib.decompress(datos, -15) if i.compress_type == 8 else datos)
        except Exception:
            return 0
    (destino / f"{uuid}.json").write_text(json.dumps(meta))
    return 1


hechos = 0
with ThreadPoolExecutor(3) as ex:
    for ok in ex.map(bajar, sel):
        hechos += ok
        if hechos % 100 == 0:
            print(hechos, flush=True)
print("Listo:", hechos)
