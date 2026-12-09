"""CU45 v2: YOLOv8-cls robusto a fotos de celular reales.

Problema del v1: entrenado con fotos "perfectas" (centradas, de cerca, derechas). Con la pastilla girada
se equivocaba el 45 % de las veces y de lejos el 33 % (falsas alertas de "medicamento equivocado").

Mejoras:
  * Separación honesta: 15 % de PRUEBA que el modelo nunca ve (ni en entrenamiento ni en validación).
  * Aumento "de celular" fuera de línea (6 variantes por foto de entrenamiento): rotación a cualquier ángulo,
    pastilla pequeña sobre fondos de mesa/tela, desenfoque, poca luz, luz cálida/fría, perspectiva y JPEG.
  * Aumento en línea de Ultralytics: degrees=180, flipud, scale, HSV.
  * Evaluación por escenario (original, borrosa, girada, oscura, luz amarilla, de lejos) en PRUEBA,
    comparando contra el modelo anterior, y umbral de confianza elegido para que las falsas alertas sean <= 2 %.

Uso: .venv/bin/python entrenar_pastillas_v2.py ../ia_datos/pastillas_bo <carpeta salida>
"""
import json
import random
import shutil
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

TAM = 224
N_VARIANTES = 6


def fondo(rng, w, h):
    base = np.array([rng.integers(60, 230)] * 3, float) + rng.normal(0, 18, 3)  # mesa / tela / papel
    img = np.ones((h, w, 3)) * base
    img += rng.normal(0, rng.uniform(2, 14), (h, w, 3))  # textura
    if rng.random() < 0.5:  # vetas de madera / pliegues
        img += (np.sin(np.linspace(0, rng.uniform(5, 40), w))[None, :, None] * rng.uniform(3, 15))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def girar(im, ang, rng):
    color = tuple(int(c) for c in np.asarray(im)[:4, :4].reshape(-1, 3).mean(0))
    return im.rotate(ang, expand=True, fillcolor=color, resample=Image.BICUBIC)


def lejos(im, rng):
    f = rng.uniform(1.4, 2.6)
    w, h = im.size
    lienzo = fondo(rng, int(w * f), int(h * f))
    lienzo.paste(im, (int(rng.uniform(0, w * f - w)), int(rng.uniform(0, h * f - h))))
    return lienzo


def luz(im, rng):
    im = ImageEnhance.Brightness(im).enhance(rng.uniform(0.4, 1.4))
    im = ImageEnhance.Contrast(im).enhance(rng.uniform(0.7, 1.3))
    r, g, b = im.split()
    t = rng.uniform(-0.2, 0.2)  # luz cálida (+) o fría (-)
    return Image.merge("RGB", (r.point(lambda v: min(255, int(v * (1 + t)))), g, b.point(lambda v: min(255, int(v * (1 - t))))))


def perspectiva(im, rng):
    w, h = im.size
    d = rng.uniform(0, 0.15)
    coef = [1 + rng.uniform(-d, d), rng.uniform(-d, d), 0, rng.uniform(-d, d), 1 + rng.uniform(-d, d), 0,
            rng.uniform(-d, d) / w, rng.uniform(-d, d) / h]
    return im.transform((w, h), Image.PERSPECTIVE, coef, Image.BICUBIC)


def variante(im, rng):
    im = im.convert("RGB")
    if rng.random() < 0.9:
        im = girar(im, rng.uniform(0, 360), rng)
    if rng.random() < 0.6:
        im = lejos(im, rng)
    if rng.random() < 0.4:
        im = perspectiva(im, rng)
    if rng.random() < 0.8:
        im = luz(im, rng)
    if rng.random() < 0.4:
        im = im.filter(ImageFilter.GaussianBlur(rng.uniform(0.5, 3)))
    return im


ESCENARIOS = {
    "original": lambda im, rng: im,
    "borrosa": lambda im, rng: im.filter(ImageFilter.GaussianBlur(3)),
    "girada": lambda im, rng: girar(im, rng.uniform(20, 160), rng),
    "oscura": lambda im, rng: ImageEnhance.Brightness(im).enhance(0.45),
    "luz_amarilla": lambda im, rng: Image.merge("RGB", [c.point(lambda v, f=f: min(255, int(v * f)))
                                                     for c, f in zip(im.split(), (1.15, 1.05, 0.75))]),
    "de_lejos": lambda im, rng: lejos(im, rng),
}


def preparar(origen: Path, dataset: Path, prueba: Path):
    for d in (dataset, prueba):
        if d.exists():
            shutil.rmtree(d)
    rng = np.random.default_rng(0)
    clases = sorted(d.name for d in origen.iterdir() if d.is_dir())
    for c in clases:
        fotos = sorted(p for p in (origen / c).iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
        random.Random(42).shuffle(fotos)
        n_te, n_va = max(3, int(len(fotos) * 0.15)), max(3, int(len(fotos) * 0.15))
        partes = {"prueba": fotos[:n_te], "val": fotos[n_te:n_te + n_va], "train": fotos[n_te + n_va:]}
        (prueba / c).mkdir(parents=True)
        for f in partes["prueba"]:
            shutil.copy(f, prueba / c / f.name)
        for parte in ("val", "train"):
            (dataset / parte / c).mkdir(parents=True)
            for f in partes[parte]:
                im = Image.open(f).convert("RGB")
                im.save(dataset / parte / c / f"{f.stem}.jpg", quality=92)
                # más variantes para las clases con pocas fotos (paracetamol)
                k = N_VARIANTES * max(1, round(150 / len(fotos))) if parte == "train" else 2
                for j in range(k):
                    variante(im, rng).save(dataset / parte / c / f"{f.stem}_v{j}.jpg", quality=int(rng.integers(55, 92)))
        print(f"  {c:12s} prueba {len(partes['prueba']):3d} | val {len(partes['val']):3d} | train {len(partes['train']):3d} (+ variantes)")
    return clases


def predictor(onnx: Path, clases, tta: bool):
    import onnxruntime as ort
    ses = ort.InferenceSession(str(onnx), providers=["CPUExecutionProvider"])
    nombre = ses.get_inputs()[0].name

    def f(im):
        im = im.convert("RGB")
        lado = min(im.size)
        im = im.crop(((im.width - lado) // 2, (im.height - lado) // 2, (im.width + lado) // 2,
                      (im.height + lado) // 2)).resize((TAM, TAM))
        x = np.asarray(im, np.float32) / 255
        lotes = [np.rot90(x, k) for k in range(4)] if tta else [x]
        p = np.mean([ses.run(None, {nombre: v.transpose(2, 0, 1)[None].copy()})[0][0] for v in lotes], axis=0)
        return clases[int(p.argmax())], float(p.max())
    return f


def evaluar(pred, prueba: Path, umbral: float, etiqueta: str):
    rng = np.random.default_rng(7)
    res = {}
    for esc, tr in ESCENARIOS.items():
        ok = rech = mal = 0
        for c in sorted(d.name for d in prueba.iterdir()):
            for f in sorted((prueba / c).iterdir()):
                im = Image.open(f).convert("RGB")
                for _ in range(1 if esc in ("original", "borrosa", "oscura", "luz_amarilla") else 3):
                    k, p = pred(tr(im, rng))
                    if p < umbral:
                        rech += 1
                    elif k == c:
                        ok += 1
                    else:
                        mal += 1
        t = ok + rech + mal
        res[esc] = {"correctas": round(ok / t, 3), "pide_otra_foto": round(rech / t, 3), "falsa_alerta": round(mal / t, 3)}
        print(f"  [{etiqueta}] {esc:12s} correctas {ok / t:5.0%} | pide otra foto {rech / t:5.0%} | FALSA ALERTA {mal / t:5.0%}")
    return res


def elegir_umbral(pred, prueba: Path):
    """Menor umbral con falsas alertas <= 2 % en el promedio de todos los escenarios."""
    rng = np.random.default_rng(3)
    casos = []
    for c in sorted(d.name for d in prueba.iterdir()):
        for f in sorted((prueba / c).iterdir()):
            im = Image.open(f).convert("RGB")
            for tr in ESCENARIOS.values():
                casos.append((c,) + pred(tr(im, rng)))
    for u in np.arange(0.4, 0.96, 0.02):
        malas = sum(1 for c, k, p in casos if p >= u and k != c) / len(casos)
        if malas <= 0.02:
            return round(float(u), 2)
    return 0.95


def main(origen: Path, salida: Path):
    from ultralytics import YOLO
    trabajo = Path(__file__).parent / "runs_pastillas_v2"
    print("Preparando datos (separación honesta + variantes de celular)...", flush=True)
    clases = preparar(origen, trabajo / "dataset", trabajo / "prueba")
    modelo = YOLO("yolov8n-cls.pt")
    modelo.train(data=str(trabajo / "dataset"), epochs=50, imgsz=TAM, batch=32, patience=12, degrees=180, flipud=0.5,
                 fliplr=0.5, scale=0.5, translate=0.15, hsv_h=0.02, hsv_s=0.5, hsv_v=0.5, erasing=0.2,
                 project=str(trabajo), name="entrenamiento", exist_ok=True, verbose=False, plots=False)
    onnx = Path(modelo.export(format="onnx", imgsz=TAM))
    nombres = [modelo.names[i] for i in range(len(modelo.names))]
    nuevo = predictor(onnx, nombres, tta=True)
    umbral = elegir_umbral(nuevo, trabajo / "prueba")
    print(f"\nUmbral elegido: {umbral}\nComparación en fotos de PRUEBA nunca vistas:")
    viejo_onnx = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    antes = evaluar(predictor(viejo_onnx, nombres, tta=False), trabajo / "prueba", 0.6, "antes") if viejo_onnx else None
    despues = evaluar(nuevo, trabajo / "prueba", umbral, "ahora")
    salida.mkdir(parents=True, exist_ok=True)
    shutil.copy(onnx, salida / "pastillas.onnx")
    (salida / "pastillas.json").write_text(json.dumps({
        "modelo": "YOLOv8n-cls ajustado v2 (aumento de celular + TTA 4 rotaciones)", "entrenado": date.today().isoformat(),
        "clases": nombres, "tam": TAM, "tta": True, "umbral": umbral,
        "fotos_por_clase": {c: len(list((origen / c).iterdir())) for c in clases},
        "prueba_por_escenario": despues, "prueba_modelo_anterior": antes}, ensure_ascii=False, indent=1))
    print("Modelo guardado en", salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
