"""CU46: entrena el modelo de riesgo de inasistencia con 110.527 citas reales (Medical Appointment No Shows,
Vitória, Brasil, 2016; publicado en Kaggle). Antes los pesos estaban fijados a mano.

Solo se usan variables que el sistema también conoce de cada cita:
  inasistencias_previas, citas_previas, dias_anticipacion (log), primera_vez, edad, recordatorio, lunes, sabado
Separación TEMPORAL honesta: se entrena con las citas más antiguas y se prueba con las más recientes.

Uso: .venv/bin/python entrenar_inasistencias.py ../ia_datos/noshow/noshow.csv <salida inasistencias.json>
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

VARIABLES = ["inasistencias_previas", "citas_previas", "log_dias_anticipacion", "primera_vez", "edad_decadas",
             "recordatorio", "lunes", "sabado"]


def preparar(csv: Path) -> pd.DataFrame:
    d = pd.read_csv(csv)
    d["agendada"] = pd.to_datetime(d["ScheduledDay"]).dt.tz_localize(None)
    d["cita"] = pd.to_datetime(d["AppointmentDay"]).dt.tz_localize(None)
    d = d[(d["Age"] >= 0) & (d["cita"].dt.normalize() >= d["agendada"].dt.normalize())].copy()
    d["falto"] = (d["No-show"] == "Yes").astype(int)
    d = d.sort_values(["PatientId", "cita", "agendada"])
    g = d.groupby("PatientId")
    d["citas_previas"] = g.cumcount()
    d["inasistencias_previas"] = g["falto"].cumsum() - d["falto"]
    dias = (d["cita"].dt.normalize() - d["agendada"].dt.normalize()).dt.days.clip(0, 180)
    d["log_dias_anticipacion"] = np.log1p(dias)
    d["primera_vez"] = (d["citas_previas"] == 0).astype(int)
    d["edad_decadas"] = d["Age"].clip(0, 100) / 10
    d["recordatorio"] = d["SMS_received"]
    d["lunes"] = (d["cita"].dt.weekday == 0).astype(int)
    d["sabado"] = (d["cita"].dt.weekday == 5).astype(int)
    return d.sort_values("cita")


def main(csv: Path, salida: Path):
    d = preparar(csv)
    corte = d["cita"].quantile(0.8)
    tr, te = d[d["cita"] < corte], d[d["cita"] >= corte]
    print(f"Citas: {len(d)} | faltaron {d['falto'].mean():.1%} | entrenamiento {len(tr)} | prueba {len(te)} (posteriores al {corte.date()})")
    X, y, Xt, yt = tr[VARIABLES].values, tr["falto"].values, te[VARIABLES].values, te["falto"].values
    lr = LogisticRegression(max_iter=2000).fit(X, y)
    hgb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0).fit(X, y)
    p, ph = lr.predict_proba(Xt)[:, 1], hgb.predict_proba(Xt)[:, 1]
    auc, auc_h = roc_auc_score(yt, p), roc_auc_score(yt, ph)
    print(f"AUC regresión logística {auc:.3f} | Gradient Boosting {auc_h:.3f} | azar 0.500")
    print(f"Brier (calibración, menor es mejor): {brier_score_loss(yt, p):.4f} vs base {brier_score_loss(yt, np.full_like(p, y.mean())):.4f}")
    # niveles: ALTO = 20 % de citas con más riesgo; MEDIO = siguiente 30 %
    u_alto, u_medio = float(np.quantile(p, 0.80)), float(np.quantile(p, 0.50))
    niveles = {}
    for nom, m in (("ALTO", p >= u_alto), ("MEDIO", (p >= u_medio) & (p < u_alto)), ("BAJO", p < u_medio)):
        niveles[nom] = {"citas": round(float(m.mean()), 3), "faltan_realmente": round(float(yt[m].mean()), 3)}
        print(f"  {nom:5s}: {m.mean():.0%} de las citas, de ellas faltó el {yt[m].mean():.0%}")
    captura = yt[p >= u_alto].sum() / yt.sum()
    print(f"Llamando solo al 20 % de riesgo ALTO se alcanza al {captura:.0%} de quienes iban a faltar (azar: 20 %)")
    coef = dict(zip(VARIABLES, [round(float(c), 4) for c in lr.coef_[0]]))
    print("Coeficientes:", coef)
    salida.write_text(json.dumps({
        "modelo": "Regresión logística", "dataset": "Medical Appointment No Shows (110.527 citas, Brasil 2016)",
        "entrenado": date.today().isoformat(), "intercepto": round(float(lr.intercept_[0]), 4), "coeficientes": coef,
        "umbral_alto": round(u_alto, 4), "umbral_medio": round(u_medio, 4),
        "prueba": {"auc": round(auc, 3), "auc_gradient_boosting": round(auc_h, 3), "niveles": niveles,
                   "captura_alto": round(float(captura), 3)}}, ensure_ascii=False, indent=1))
    print("Guardado en", salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
