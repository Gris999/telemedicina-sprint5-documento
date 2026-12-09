"""Descarga miniaturas (256 px) de ISIC: lesiones malignas y benignas, CC-0/CC-BY."""
import json, sys, urllib.request, urllib.parse
from pathlib import Path
DEST = Path(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
api = "https://api.isic-archive.com/api/v2/images/search/"
meta = []
for clase, q in (("maligna", "diagnosis_1:Malignant"), ("benigna", "diagnosis_1:Benign")):
    (DEST / clase).mkdir(parents=True, exist_ok=True)
    url = f"{api}?{urllib.parse.urlencode({'query': q, 'limit': 100})}"
    n = 0
    while url and n < N:
        d = json.load(urllib.request.urlopen(url, timeout=60))
        for r in d["results"]:
            if n >= N: break
            if r["metadata"].get("acquisition", {}).get("image_type") != "dermoscopic": continue
            f = DEST / clase / f"{r['isic_id']}.jpg"
            if not f.exists():
                urllib.request.urlretrieve(r["files"]["thumbnail_256"]["url"], f)
            meta.append({"id": r["isic_id"], "clase": clase, "licencia": r["copyright_license"]}); n += 1
        url = d.get("next")
    print(clase, n, flush=True)
(DEST / "metadatos.json").write_text(json.dumps(meta))
