"""CU45: entrena YOLOv8n (clasificación) para reconocer las pastillas del tratamiento.

Fotos: una carpeta por medicamento, ~50 fotos cada una, tomadas con el celular (distintos fondos,
luz y ángulos). El nombre de la carpeta es el nombre del medicamento tal como aparece en la receta:

    ia_datos/pastillas/
        paracetamol/  *.jpg
        ibuprofeno/   *.jpg
        amoxicilina/  *.jpg

Uso: .venv/bin/python entrenar_pastillas.py ../ia_datos/pastillas ../codigo/backend_Telemedicina/app/modules/sprint5/modelos
Funciona igual en Google Colab (pip install ultralytics y subir la carpeta).
"""
import json
import random
import shutil
import sys
from datetime import date
from pathlib import Path

from ultralytics import YOLO


def preparar(origen: Path, destino: Path, prueba: float = 0.2) -> list[str]:
    """Separa 80 % entrenamiento / 20 % validación en el formato que espera YOLO."""
    if destino.exists():
        shutil.rmtree(destino)
    clases = sorted(d.name for d in origen.iterdir() if d.is_dir())
    for c in clases:
        fotos = sorted(p for p in (origen / c).iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".heic"})
        if len(fotos) < 10:
            raise SystemExit(f"'{c}' tiene {len(fotos)} fotos; se necesitan al menos 10 (ideal ~50)")
        random.Random(42).shuffle(fotos)
        corte = max(2, int(len(fotos) * prueba))
        for parte, lista in (("val", fotos[:corte]), ("train", fotos[corte:])):
            (destino / parte / c).mkdir(parents=True, exist_ok=True)
            for f in lista:
                shutil.copy(f, destino / parte / c / f.name)
    return clases


def main(origen: Path, salida: Path):
    trabajo = Path(__file__).parent / "runs_pastillas"
    clases = preparar(origen, trabajo / "dataset")
    modelo = YOLO("yolov8n-cls.pt")  # pesos preentrenados en ImageNet (~6 MB)
    modelo.train(data=str(trabajo / "dataset"), epochs=40, imgsz=224, batch=16, patience=10,
                 project=str(trabajo), name="entrenamiento", exist_ok=True, verbose=False)
    metricas = modelo.val(data=str(trabajo / "dataset"), split="val", verbose=False)
    onnx = Path(modelo.export(format="onnx", imgsz=224))
    salida.mkdir(parents=True, exist_ok=True)
    shutil.copy(onnx, salida / "pastillas.onnx")
    nombres = [modelo.names[i] for i in range(len(modelo.names))]
    (salida / "pastillas.json").write_text(json.dumps({
        "modelo": "YOLOv8n-cls ajustado", "entrenado": date.today().isoformat(), "clases": nombres, "tam": 224,
        "fotos_por_clase": {c: len(list((origen / c).iterdir())) for c in clases},
        "exactitud_top1_validacion": round(float(metricas.top1), 3)}, ensure_ascii=False))
    print("Clases:", nombres, "| exactitud top-1:", round(float(metricas.top1), 3))
    print("Modelo guardado en", salida / "pastillas.onnx")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
