"""CU44: entrena una red neuronal pequeña (MLP) con COUGHVID para clasificar la tos en SECA o PRODUCTIVA.

Uso: .venv/bin/python entrenar_tos.py <carpeta public_dataset> <salida tos_mlp.json>

Etiquetas: las de los expertos de COUGHVID (labels_N.cough_type = dry / wet), solo grabaciones con
cough_detected >= 0.8. Las características se calculan con la misma función que usa el backend
(app.modules.sprint5.algoritmos.vector_tos), así entrenamiento y uso real coinciden.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

BACKEND = Path(__file__).resolve().parents[1] / "codigo" / "backend_Telemedicina"
sys.path.insert(0, str(BACKEND))
from app.modules.sprint5.algoritmos import vector_tos  # noqa: E402

FS = 16000
CLASES = {"dry": "SECA", "wet": "PRODUCTIVA"}


def etiqueta(meta: dict):
    votos = [meta[k].get("cough_type") for k in meta if k.startswith("expert_labels")]
    votos = [CLASES[v] for v in votos if v in CLASES]
    if not votos:
        return None
    valores, cuenta = np.unique(votos, return_counts=True)
    return valores[cuenta.argmax()] if cuenta.max() > len(votos) / 2 else None


def leer_audio(ruta: Path) -> np.ndarray:
    crudo = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(ruta), "-ac", "1", "-ar", str(FS), "-f", "f32le", "-"],
                           capture_output=True, check=True).stdout
    return np.frombuffer(crudo, dtype=np.float32)


def main(carpeta: Path, salida: Path):
    X, y = [], []
    for jf in sorted(carpeta.glob("*.json")):
        meta = json.loads(jf.read_text())
        if float(meta.get("cough_detected", 0)) < 0.8:
            continue
        clase = etiqueta(meta)
        if clase is None:
            continue
        audio = next((jf.with_suffix(ext) for ext in (".webm", ".ogg", ".wav") if jf.with_suffix(ext).exists()), None)
        if audio is None:
            continue
        try:
            X.append(vector_tos(leer_audio(audio), FS))
            y.append(clase)
        except Exception:
            continue
    X, y = np.array(X), np.array(y)
    print("Muestras:", len(y), dict(zip(*np.unique(y, return_counts=True))))

    xtr, xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    esc = StandardScaler().fit(xtr)
    mlp = MLPClassifier(hidden_layer_sizes=(32, 16), alpha=1e-3, max_iter=600, early_stopping=True, random_state=42)
    # COUGHVID tiene más tos seca que productiva: se equilibra repitiendo la clase minoritaria
    clases, n = np.unique(ytr, return_counts=True)
    idx = np.concatenate([np.random.default_rng(0).choice(np.where(ytr == c)[0], n.max()) for c in clases])
    mlp.fit(esc.transform(xtr[idx]), ytr[idx])
    pred = mlp.predict(esc.transform(xte))
    reporte = classification_report(yte, pred, output_dict=True)
    print(classification_report(yte, pred))
    print(confusion_matrix(yte, pred, labels=list(mlp.classes_)))

    salida.write_text(json.dumps({
        "modelo": "MLP (32, 16) ReLU", "dataset": "COUGHVID (Orlandic et al., 2021), etiquetas de expertos",
        "entrenado": date.today().isoformat(), "muestras_entrenamiento": int(len(idx)), "muestras_prueba": int(len(yte)),
        "exactitud_prueba": round(reporte["accuracy"], 3), "f1_macro": round(reporte["macro avg"]["f1-score"], 3),
        "clases": list(mlp.classes_), "media": esc.mean_.tolist(), "escala": esc.scale_.tolist(),
        "pesos": [w.tolist() for w in mlp.coefs_], "sesgos": [b.tolist() for b in mlp.intercepts_]}))
    print("Modelo guardado en", salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
