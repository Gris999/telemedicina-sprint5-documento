"""CU43 v2 (aumento de celular: desenfoque, lejanía, luz, rotación; evaluación por escenario): ajusta una red ya entrenada (MobileNetV3-Small, ImageNet) para estimar si una lesión de piel
es sospechosa (maligna) o no, con imágenes públicas de ISIC. Exporta a ONNX para usarla en el backend.

Uso: .venv/bin/python entrenar_piel.py <carpeta isic con maligna/ y benigna/> <salida piel.onnx>
"""
import json
import sys
from datetime import date
from pathlib import Path

import torch
from sklearn.metrics import classification_report, roc_auc_score
from torch import nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models, transforms
import random
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


class DeCelular:
    """Simula fotos de piel tomadas con celular: lesión más pequeña (de lejos), borrosa, poca luz o luz cálida."""
    def __call__(self, im):
        im = im.convert("RGB")
        if random.random() < 0.5:
            f = random.uniform(1.2, 2.6)
            w, h = im.size
            tono = tuple(int(x) for x in np.asarray(im).reshape(-1, 3)[: w * 8].mean(0))
            lienzo = Image.new("RGB", (int(w * f), int(h * f)), tono)
            lienzo.paste(im, (int(random.uniform(0, w * f - w)), int(random.uniform(0, h * f - h))))
            im = lienzo
        if random.random() < 0.5:
            im = im.filter(ImageFilter.GaussianBlur(random.uniform(0.5, 3.5)))
        if random.random() < 0.5:
            im = ImageEnhance.Brightness(im).enhance(random.uniform(0.45, 1.3))
        if random.random() < 0.3:
            r, g, b = im.split()
            t = random.uniform(-0.2, 0.2)
            im = Image.merge("RGB", (r.point(lambda v: min(255, int(v * (1 + t)))), g, b.point(lambda v: min(255, int(v * (1 - t))))))
        return im


ESCENARIOS = {
    "original": lambda i: i,
    "borrosa": lambda i: i.filter(ImageFilter.GaussianBlur(3)),
    "oscura": lambda i: ImageEnhance.Brightness(i).enhance(0.5),
    "de_lejos": lambda i: (lambda w, h, t: (lambda l: (l.paste(i, (w // 2, h // 2)), l)[1])(Image.new("RGB", (w * 2, h * 2), t)))(
        i.size[0], i.size[1], tuple(int(x) for x in np.asarray(i.convert("RGB")).reshape(-1, 3)[:2000].mean(0))),
}


TAM = 224
MEDIA, DESV = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]


def main(carpeta: Path, salida: Path):
    torch.manual_seed(42)
    random.seed(42)
    entrenamiento = transforms.Compose([DeCelular(), transforms.RandomRotation(180), transforms.RandomResizedCrop(TAM, scale=(0.6, 1)),
                                        transforms.RandomHorizontalFlip(),
                                        transforms.RandomVerticalFlip(), transforms.ColorJitter(0.2, 0.2, 0.2),
                                        transforms.ToTensor(), transforms.Normalize(MEDIA, DESV)])
    prueba = transforms.Compose([transforms.Resize(TAM), transforms.CenterCrop(TAM), transforms.ToTensor(),
                                 transforms.Normalize(MEDIA, DESV)])
    base = datasets.ImageFolder(carpeta)
    n_te = len(base) // 5
    tr_idx, te_idx = random_split(range(len(base)), [len(base) - n_te, n_te], generator=torch.Generator().manual_seed(42))
    ds_tr = torch.utils.data.Subset(datasets.ImageFolder(carpeta, entrenamiento), list(tr_idx))
    ds_te = torch.utils.data.Subset(datasets.ImageFolder(carpeta, prueba), list(te_idx))
    clases = base.classes  # ['benigna', 'maligna']
    i_mal = clases.index("maligna")

    red = models.mobilenet_v3_small(weights=models.MobileNet_V3_Small_Weights.IMAGENET1K_V1)
    red.classifier[3] = nn.Linear(red.classifier[3].in_features, 2)
    disp = "mps" if torch.backends.mps.is_available() else "cpu"
    red.to(disp)
    opt = torch.optim.AdamW(red.parameters(), lr=3e-4, weight_decay=1e-4)
    perdida = nn.CrossEntropyLoss()
    for epoca in range(14):
        red.train()
        total = 0.0
        for x, y in DataLoader(ds_tr, batch_size=32, shuffle=True):
            x, y = x.to(disp), y.to(disp)
            opt.zero_grad()
            l = perdida(red(x), y)
            l.backward()
            opt.step()
            total += l.item() * len(y)
        print(f"época {epoca + 1}: pérdida {total / len(ds_tr):.3f}", flush=True)

    red.eval()
    ys, ps = [], []
    with torch.no_grad():
        for x, y in DataLoader(ds_te, batch_size=64):
            ps += torch.softmax(red(x.to(disp)), 1)[:, i_mal].cpu().tolist()
            ys += y.tolist()
    pred = [i_mal if p >= 0.5 else 1 - i_mal for p in ps]
    rep = classification_report(ys, pred, target_names=clases, output_dict=True)
    auc = roc_auc_score([int(v == i_mal) for v in ys], ps)
    print(classification_report(ys, pred, target_names=clases), "AUC", round(auc, 3))

    # evaluación por escenario "de celular" en las imágenes de prueba (nunca vistas)
    escenarios = {}
    crudas = datasets.ImageFolder(carpeta)
    for nom, tr in ESCENARIOS.items():
        yy, pp = [], []
        with torch.no_grad():
            for i in list(te_idx):
                im, y = crudas[i]
                x = prueba(tr(im.convert("RGB"))).unsqueeze(0).to(disp)
                pp.append(torch.softmax(red(x), 1)[0, i_mal].item()); yy.append(int(y == i_mal))
        yy, pp = np.array(yy), np.array(pp)
        escenarios[nom] = {"detecta_malignas": round(float((pp[yy == 1] >= 0.5).mean()), 3),
                           "falsa_alarma": round(float((pp[yy == 0] >= 0.5).mean()), 3), "auc": round(float(roc_auc_score(yy, pp)), 3)}
        print(f"  {nom:9s} detecta malignas {escenarios[nom]['detecta_malignas']:.0%} | falsa alarma {escenarios[nom]['falsa_alarma']:.0%} | AUC {escenarios[nom]['auc']}", flush=True)

    red.to("cpu")
    torch.save(red.state_dict(), salida.with_suffix(".pt"))
    torch.onnx.export(red, torch.randn(1, 3, TAM, TAM), salida, input_names=["imagen"], output_names=["logits"],
                      dynamic_axes={"imagen": {0: "n"}}, opset_version=17)
    salida.with_suffix(".json").write_text(json.dumps({
        "modelo": "MobileNetV3-Small (ImageNet) ajustado", "dataset": "ISIC Archive, miniaturas dermatoscópicas",
        "entrenado": date.today().isoformat(), "clases": clases, "tam": TAM, "media": MEDIA, "desv": DESV,
        "imagenes_entrenamiento": len(ds_tr), "imagenes_prueba": len(ds_te),
        "exactitud_prueba": round(rep["accuracy"], 3), "auc_prueba": round(auc, 3), "escenarios_celular": escenarios,
        "aumento": "fotos de celular (lejos, borrosa, luz, rotación)"}, ensure_ascii=False))
    print("Modelo guardado en", salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
