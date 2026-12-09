"""CU44 v2: entrena dos modelos con COUGHVID y los exporta a ONNX para el backend.

  1) TIPO  : tos SECA vs PRODUCTIVA (con flema)         -> etiqueta de expertos  cough_type
  2) SALUD : tos SANA vs CON_SIGNOS respiratorios        -> etiqueta de expertos  diagnosis
             (healthy_cough  vs  upper/lower infection, obstructive disease, COVID-19)

Mejoras frente a v1:
  * Características v2 (72) calculadas con la MISMA función que usa el backend (vector_tos_v2).
  * Aumento de datos "de celular": ruido de casa, cambio de volumen, filtro de micrófono de teléfono,
    ecualización aleatoria y eco de habitación. Solo se aumenta el conjunto de ENTRENAMIENTO.
  * Se comparan Regresión logística, MLP y Gradient Boosting con validación cruzada estratificada (5 pliegues)
    por exactitud balanceada; el mejor se calibra (probabilidades honestas) y se exporta a ONNX.
  * Se mide en prueba limpia y en prueba "de celular" (aumentada) para conocer la robustez real.
  * Se elige un umbral de abstención: por debajo, el resultado es NO_CONCLUYENTE.

Uso: .venv/bin/python entrenar_tos_v2.py <carpeta public_dataset> <carpeta modelos del backend>
"""
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BACKEND = Path(__file__).resolve().parents[1] / "codigo" / "backend_Telemedicina"
sys.path.insert(0, str(BACKEND))
from app.modules.sprint5.algoritmos import vector_tos_v2  # noqa: E402

FS = 16000
N_AUMENTOS = 3
TIPO = {"dry": "SECA", "wet": "PRODUCTIVA"}
SALUD = {"healthy_cough": "SANA", "upper_infection": "CON_SIGNOS", "lower_infection": "CON_SIGNOS",
         "obstructive_disease": "CON_SIGNOS", "COVID-19": "CON_SIGNOS"}


def mayoria(meta: dict, campo: str, mapa: dict):
    votos = [mapa[meta[k][campo]] for k in meta if k.startswith("expert_labels") and meta[k].get(campo) in mapa]
    if not votos:
        return None
    v, c = np.unique(votos, return_counts=True)
    return v[c.argmax()] if c.max() > len(votos) / 2 else None


def leer_audio(ruta: Path) -> np.ndarray:
    crudo = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(ruta), "-ac", "1", "-ar", str(FS), "-f", "f32le", "-"],
                           capture_output=True, check=True).stdout
    return np.frombuffer(crudo, dtype=np.float32).astype(float)


def aumentar(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Simula grabar con un celular en una casa."""
    y = x * rng.uniform(0.2, 1.0)
    if rng.random() < 0.8:  # micrófono de teléfono: recorta graves y agudos
        lo, hi = rng.uniform(80, 300), rng.uniform(3500, 7500)
        y = sosfilt(butter(2, [lo, hi], btype="band", fs=FS, output="sos"), y)
    if rng.random() < 0.6:  # ecualización aleatoria (otro micrófono)
        g = rng.uniform(-6, 6)
        y = y + (10 ** (g / 20) - 1) * sosfilt(butter(1, rng.uniform(800, 2500), btype="high", fs=FS, output="sos"), y)
    if rng.random() < 0.5:  # eco corto de habitación
        n = int(FS * rng.uniform(0.05, 0.25))
        rir = rng.normal(0, 1, n) * np.exp(-np.linspace(0, rng.uniform(4, 9), n))
        rir[0] = 1.0
        y = np.convolve(y, rir / np.abs(rir).sum() * 3)[: len(y)]
    snr = rng.uniform(8, 35)  # ruido de casa (rosa)
    ruido = np.cumsum(rng.normal(0, 1, len(y)))
    ruido = ruido - np.convolve(ruido, np.ones(400) / 400, "same")
    ruido *= np.sqrt(np.mean(y ** 2) / (np.mean(ruido ** 2) + 1e-12) / 10 ** (snr / 10))
    return y + ruido


def procesar(arg):
    ruta, semilla = arg
    try:
        x = leer_audio(ruta)
        if len(x) < FS // 2:
            return None
        rng = np.random.default_rng(semilla)
        limpio = vector_tos_v2(x, FS)
        aumentados = [vector_tos_v2(aumentar(x, rng), FS) for _ in range(N_AUMENTOS)]
        return limpio, aumentados
    except Exception:
        return None


def cargar(carpeta: Path):
    filas = []
    for jf in sorted(carpeta.glob("*.json")):
        meta = json.loads(jf.read_text())
        if float(meta.get("cough_detected", 0)) < 0.8:
            continue
        tipo, salud = mayoria(meta, "cough_type", TIPO), mayoria(meta, "diagnosis", SALUD)
        if tipo is None and salud is None:
            continue
        audio = next((jf.with_suffix(e) for e in (".webm", ".ogg", ".wav") if jf.with_suffix(e).exists()), None)
        if audio:
            filas.append((audio, tipo, salud))
    print("Grabaciones con etiqueta de experto:", len(filas), flush=True)
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(procesar, [(a, i) for i, (a, _, _) in enumerate(filas)], chunksize=16))
    datos = [(r[0], r[1], t, s) for r, (_, t, s) in zip(res, filas) if r is not None]
    print("Procesadas:", len(datos), flush=True)
    return datos


def candidatos():
    return {
        "Regresión logística": make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=3000, class_weight="balanced")),
        "Red neuronal (MLP)": make_pipeline(StandardScaler(), MLPClassifier((64, 32), alpha=3e-3, max_iter=800,
                                                                             early_stopping=True, random_state=0)),
        "Gradient Boosting": HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
                                                            l2_regularization=1.0, class_weight="balanced", random_state=0),
    }


def expandir(idx, limpio, aum, y):
    X = np.vstack([limpio[idx]] + [aum[idx, k] for k in range(N_AUMENTOS)])
    return X, np.tile(y[idx], N_AUMENTOS + 1)


def balancear(X, y, rng):
    c, n = np.unique(y, return_counts=True)
    idx = np.concatenate([rng.choice(np.where(y == k)[0], n.max(), replace=True) for k in c])
    return X[idx], y[idx]


def entrenar_tarea(nombre, limpio, aum, y, salida: Path):
    print(f"\n=== {nombre}: {dict(zip(*np.unique(y, return_counts=True)))}", flush=True)
    rng = np.random.default_rng(0)
    idx_tr, idx_te = train_test_split(np.arange(len(y)), test_size=0.2, stratify=y, random_state=42)
    # 1) Selección de modelo con validación cruzada (pliegues por grabación: los aumentos de una grabación
    #    nunca están a la vez en entrenamiento y validación)
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    puntajes = {}
    for nom, mod in candidatos().items():
        ps = []
        for a, b in cv.split(idx_tr, y[idx_tr]):
            Xa, ya = balancear(*expandir(idx_tr[a], limpio, aum, y), rng)
            m = mod.fit(Xa, ya)
            Xb = np.vstack([limpio[idx_tr[b]], aum[idx_tr[b], 0]])
            ps.append(balanced_accuracy_score(np.tile(y[idx_tr[b]], 2), m.predict(Xb)))
        puntajes[nom] = float(np.mean(ps))
        print(f"  CV {nom:22s} exactitud balanceada = {puntajes[nom]:.3f} ± {np.std(ps):.3f}", flush=True)
    mejor = max(puntajes, key=puntajes.get)
    print("  Mejor:", mejor, flush=True)
    # 2) Modelo final calibrado (probabilidades honestas)
    Xtr, ytr = balancear(*expandir(idx_tr, limpio, aum, y), rng)
    final = CalibratedClassifierCV(candidatos()[mejor], method="sigmoid", cv=3).fit(Xtr, ytr)
    clases = list(final.classes_)
    # 3) Evaluación en prueba limpia y "de celular"
    res = {}
    for esc, Xte in (("limpio", limpio[idx_te]), ("celular", aum[idx_te, 0])):
        p = final.predict_proba(Xte)
        pred = np.array(clases)[p.argmax(1)]
        res[esc] = {"exactitud_balanceada": round(balanced_accuracy_score(y[idx_te], pred), 3),
                    "matriz": confusion_matrix(y[idx_te], pred, labels=clases).tolist()}
        print(f"  Prueba {esc}: exactitud balanceada {res[esc]['exactitud_balanceada']}")
        print(classification_report(y[idx_te], pred, digits=3))
    # 4) Umbral de abstención: la menor confianza que deja >= 80 % de casos respondidos con más exactitud
    p = final.predict_proba(np.vstack([limpio[idx_te], aum[idx_te, 0]]))
    yy = np.tile(y[idx_te], 2)
    conf, pred = p.max(1), np.array(clases)[p.argmax(1)]
    umbral, cobertura, exac = 0.5, 1.0, balanced_accuracy_score(yy, pred)
    for u in np.arange(0.5, 0.9, 0.01):
        m = conf >= u
        if m.mean() < 0.8:
            break
        umbral, cobertura, exac = float(u), float(m.mean()), float(balanced_accuracy_score(yy[m], pred[m]))
    print(f"  Umbral de abstención {umbral:.2f}: responde el {cobertura:.0%} de los casos con exactitud {exac:.3f}")
    # 5) Exportar a ONNX
    from skl2onnx import to_onnx
    onx = to_onnx(final, limpio[:1].astype(np.float32), options={id(final): {"zipmap": False}}, target_opset=17)
    (salida / f"tos_{nombre.lower()}.onnx").write_bytes(onx.SerializeToString())
    return {"modelo": mejor, "cv_exactitud_balanceada": {k: round(v, 3) for k, v in puntajes.items()},
            "clases": clases, "prueba": res, "umbral": round(umbral, 2), "cobertura": round(cobertura, 3),
            "exactitud_con_umbral": round(exac, 3), "n_grabaciones": int(len(y)), "n_prueba": int(len(idx_te))}


def main(carpeta: Path, salida: Path):
    datos = cargar(carpeta)
    meta = {"dataset": "COUGHVID (Orlandic et al., 2021), etiquetas de expertos", "entrenado": date.today().isoformat(),
            "caracteristicas": "vector_tos_v2 (72)", "aumentos_por_grabacion": N_AUMENTOS}
    for nombre, col in (("TIPO", 2), ("SALUD", 3)):
        sel = [d for d in datos if d[col] is not None]
        limpio = np.array([d[0] for d in sel])
        aum = np.array([d[1] for d in sel])
        y = np.array([d[col] for d in sel])
        meta[nombre.lower()] = entrenar_tarea(nombre, limpio, aum, y, salida)
    (salida / "tos_v2.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print("\nModelos guardados en", salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
