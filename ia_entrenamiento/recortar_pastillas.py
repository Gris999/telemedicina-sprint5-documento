"""CU45: arma el dataset de clasificación recortando cada pastilla (bbox) del dataset RF100 'pills' (CC BY 4.0).
Solo se usan las clases con nombre de medicamento; los recortes quedan en ia_datos/pastillas/<medicamento>/."""
import io, sys
from pathlib import Path
import pandas as pd
from PIL import Image
ORIGEN, DEST = Path(sys.argv[1]), Path(sys.argv[2])
NOMBRES = {1: "cipro", 2: "ibuphil", 3: "ibuphil_cold", 4: "xyzall"}  # Cipro 500, Ibuphil 600 mg, Ibuphil Cold 400-60, Xyzall 5mg
cuenta = {}
for pq in sorted(ORIGEN.glob("*.parquet")):
    for _, fila in pd.read_parquet(pq).iterrows():
        img = Image.open(io.BytesIO(fila["image"]["bytes"])).convert("RGB")
        for j, (bbox, cat) in enumerate(zip(fila["objects"]["bbox"], fila["objects"]["category"])):
            if cat not in NOMBRES: continue
            x, y, w, h = bbox
            m = 0.15 * max(w, h)
            rec = img.crop((max(0, x - m), max(0, y - m), min(img.width, x + w + m), min(img.height, y + h + m)))
            if min(rec.size) < 20: continue
            d = DEST / NOMBRES[cat]; d.mkdir(parents=True, exist_ok=True)
            rec.save(d / f"{pq.stem[:5]}_{fila['image_id']}_{j}.jpg", quality=92)
            cuenta[NOMBRES[cat]] = cuenta.get(NOMBRES[cat], 0) + 1
print(cuenta)
