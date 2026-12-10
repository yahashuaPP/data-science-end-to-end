"""Análisis de apoyo para las respuestas 7, 8, 9 y la Etapa 6 (no lo pide el laboratorio).

    python analisis_extra.py

1. Backtest del verano de 2016: ¿el recall cae todos los veranos o solo en 2017?
2. PSI de lead_time de cada mes de 2017 contra el mismo mes de 2016.
3. El bosque sin `country`: costo y reubicados de Portugal frente al resto.
4. Intervalo de 95 % del ahorro de mayo a agosto 2017 y su sensibilidad al costo de reubicar.
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from hotel import CATEGORICAS, COSTO_HABITACION_VACIA, COSTO_REUBICACION, NUMERICAS, OBJETIVO, UMBRALES, costo, leer


def bosque(categoricas):
    preparar = ColumnTransformer([
        ("numericas", Pipeline([("imputar", SimpleImputer(strategy="median")), ("escalar", StandardScaler())]), NUMERICAS),
        ("categoricas", Pipeline([
            ("imputar", SimpleImputer(strategy="most_frequent")),
            ("codificar", OneHotEncoder(handle_unknown="ignore", min_frequency=30, sparse_output=False)),
        ]), categoricas),
    ])
    return Pipeline([("preparar", preparar),
                     ("modelo", RandomForestClassifier(n_estimators=100, min_samples_leaf=5, random_state=42, n_jobs=-1))])


def recall(y, p, umbral):
    y = np.asarray(y)
    return ((p >= umbral) & (y == 1)).sum() / (y == 1).sum()


def psi(referencia, actual, minimo=0.0001):
    referencia, actual = np.clip(referencia, minimo, None), np.clip(actual, minimo, None)
    return float(np.sum((actual - referencia) * np.log(actual / referencia)))


def proporciones(valores, cortes):
    conteo, _ = np.histogram(valores, bins=[-np.inf] + list(cortes) + [np.inf])
    return conteo / conteo.sum()


if __name__ == "__main__":
    entrenamiento, validacion, produccion = leer("entrenamiento"), leer("validacion"), leer("produccion")
    todo = pd.concat([entrenamiento, validacion, produccion], ignore_index=True)
    todo["ym"] = pd.to_datetime(todo["arrival_date"]).dt.strftime("%Y-%m")

    print("1. Backtest: entrenado hasta abril de 2016, recall con umbral 0.5")
    hasta_abril = todo[todo["ym"] < "2016-05"]
    modelo = bosque(CATEGORICAS).fit(hasta_abril[NUMERICAS + CATEGORICAS], hasta_abril[OBJETIVO])
    for ym in ["2016-05", "2016-06", "2016-07", "2016-08"]:
        mes = todo[todo["ym"] == ym]
        p = modelo.predict_proba(mes[NUMERICAS + CATEGORICAS])[:, 1]
        print(f"   {ym}: recall {recall(mes[OBJETIVO], p, 0.5):.3f}")

    print("2. PSI de lead_time contra el mismo mes de 2016")
    for m in ["05", "06", "07", "08"]:
        ref, act = todo.loc[todo["ym"] == f"2016-{m}", "lead_time"], todo.loc[todo["ym"] == f"2017-{m}", "lead_time"]
        cortes = np.quantile(ref, np.linspace(0.1, 0.9, 9))
        print(f"   2017-{m}: {psi(proporciones(ref, cortes), proporciones(act, cortes)):.3f}")

    print("3. Con y sin country")
    y = produccion[OBJETIVO].to_numpy()
    llego, portugal = y == 0, (produccion["country"] == "PRT").to_numpy()
    julio = (pd.to_datetime(produccion["arrival_date"]).dt.month == 7).to_numpy()
    for nombre, cats in [("con country", CATEGORICAS), ("sin country", [c for c in CATEGORICAS if c != "country"])]:
        m = bosque(cats).fit(entrenamiento[NUMERICAS + cats], entrenamiento[OBJETIVO])
        pv = m.predict_proba(validacion[NUMERICAS + cats])[:, 1]
        costos = {u: costo(validacion[OBJETIVO], pv, u) for u in UMBRALES}
        umbral = min(costos, key=costos.get)
        pp = m.predict_proba(produccion[NUMERICAS + cats])[:, 1]
        marcadas = pp >= umbral
        print(f"   {nombre}: umbral {umbral}, validación {costos[umbral]} €, mayo-agosto {costo(y, pp, umbral)} €, "
              f"reubicados en julio: Portugal {marcadas[llego & portugal & julio].mean():.3f}, "
              f"resto {marcadas[llego & ~portugal & julio].mean():.3f}")
        if nombre == "con country":
            p_base, u_base = pp, umbral

    print("4. Ahorro de mayo a agosto 2017 (modelo con country)")
    rng = np.random.default_rng(0)
    ahorros = []
    for _ in range(1000):
        i = rng.integers(0, len(y), len(y))
        ahorros.append(int(y[i].sum()) * COSTO_HABITACION_VACIA - costo(y[i], p_base[i], u_base))
    marcadas = p_base >= u_base
    reubicaciones, vacias = int(((y == 0) & marcadas).sum()), int(((y == 1) & ~marcadas).sum())
    print(f"   puntual {int(y.sum()) * COSTO_HABITACION_VACIA - costo(y, p_base, u_base)} €, "
          f"IC 95 % {np.percentile(ahorros, [2.5, 97.5]).round(-2)}")
    for c in [COSTO_REUBICACION, 300, 400]:
        print(f"   si reubicar cuesta {c} €: ahorro {int(y.sum()) * COSTO_HABITACION_VACIA - (reubicaciones * c + vacias * COSTO_HABITACION_VACIA)} €")
