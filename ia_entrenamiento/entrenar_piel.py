"""CU43: ajusta una red ya entrenada (MobileNetV3-Small, ImageNet) para estimar si una lesión de piel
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

TAM = 224
MEDIA, DESV = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]


def main(carpeta: Path, salida: Path):
    torch.manual_seed(42)
    entrenamiento = transforms.Compose([transforms.RandomResizedCrop(TAM, scale=(0.7, 1)), transforms.RandomHorizontalFlip(),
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
    for epoca in range(8):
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

    red.to("cpu")
    torch.save(red.state_dict(), salida.with_suffix(".pt"))
    torch.onnx.export(red, torch.randn(1, 3, TAM, TAM), salida, input_names=["imagen"], output_names=["logits"],
                      dynamic_axes={"imagen": {0: "n"}}, opset_version=17)
    salida.with_suffix(".json").write_text(json.dumps({
        "modelo": "MobileNetV3-Small (ImageNet) ajustado", "dataset": "ISIC Archive, miniaturas dermatoscópicas",
        "entrenado": date.today().isoformat(), "clases": clases, "tam": TAM, "media": MEDIA, "desv": DESV,
        "imagenes_entrenamiento": len(ds_tr), "imagenes_prueba": len(ds_te),
        "exactitud_prueba": round(rep["accuracy"], 3), "auc_prueba": round(auc, 3)}))
    print("Modelo guardado en", salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
