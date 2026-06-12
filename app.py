from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

modelo = None
edad_min_global = 0
edad_max_global = 100


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/subir_excel", methods=["POST"])
def subir_excel():

    global modelo
    global edad_min_global
    global edad_max_global

    archivo = request.files["archivo"]

    ruta = os.path.join(
        UPLOAD_FOLDER,
        archivo.filename
    )

    archivo.save(ruta)

    df = pd.read_excel(
    ruta,
    engine="openpyxl"
    )

    columnas = [c.upper() for c in df.columns]
    df.columns = columnas

    # -------------------------
    # CREAR VARIABLE OBJETIVO
    # -------------------------

    df["FECHA_INICIO_SINTOMAS"] = pd.to_datetime(
        df["FECHA_INICIO_SINTOMAS"].astype(str),
        format="%Y%m%d"
    )

    df["FECHA_NOTIFICACION"] = pd.to_datetime(
        df["FECHA_NOTIFICACION"].astype(str),
        format="%Y%m%d"
    )

    df["DIAS_RETRASO"] = (
        df["FECHA_NOTIFICACION"]
        -
        df["FECHA_INICIO_SINTOMAS"]
    ).dt.days

    df["ATENCION_TARDIA"] = np.where(
        df["DIAS_RETRASO"] > 3,
        1,
        0
    )

    # -------------------------
    # CODIFICAR SEXO
    # -------------------------

    df["SEXO"] = (
        df["SEXO"]
        .str.upper()
        .map({
            "FEMENINO": 0,
            "MASCULINO": 1
        })
    )

    df = df.dropna(
        subset=["EDAD", "SEXO"]
    )

    # -------------------------
    # NORMALIZAR EDAD
    # -------------------------

    edad_min_global = df["EDAD"].min()
    edad_max_global = df["EDAD"].max()

    df["EDAD_NORM"] = (
        df["EDAD"] - edad_min_global
    ) / (
        edad_max_global - edad_min_global
    )

    # -------------------------
    # VARIABLES
    # -------------------------

    X = df[
        ["EDAD_NORM", "SEXO"]
    ]

    y = df[
        "ATENCION_TARDIA"
    ]

    # -------------------------
    # DIVISIÓN
    # -------------------------

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    # -------------------------
    # ENTRENAMIENTO
    # -------------------------

    modelo = LogisticRegression(
    class_weight="balanced",
    random_state=42
    )

    modelo.fit(
        X_train,
        y_train
    )

    y_pred = modelo.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    # -------------------------
    # PESOS APRENDIDOS
    # -------------------------

    w1 = float(
        modelo.coef_[0][0]
    )

    w2 = float(
        modelo.coef_[0][1]
    )

    bias = float(
        modelo.intercept_[0]
    )

    # -------------------------
    # HISTOGRAMA
    # -------------------------

    plt.figure(figsize=(6,4))

    plt.hist(df["EDAD"])

    plt.title(
        "Distribución de Edad"
    )

    plt.xlabel("Edad")

    plt.ylabel("Frecuencia")

    plt.tight_layout()

    plt.savefig(
        "static/grafico.png"
    )

    plt.close()

    return jsonify({

        "registros": len(df),

        "edad_prom":
        round(df["EDAD"].mean(),2),

        "edad_min":
        int(df["EDAD"].min()),

        "edad_max":
        int(df["EDAD"].max()),

        "accuracy":
        round(accuracy*100,2),

        "w1":
        round(w1,4),

        "w2":
        round(w2,4),

        "bias":
        round(bias,4),

        "tabla":
        df.head(10)
        .fillna("")
        .to_dict(
            orient="records"
        )

    })


@app.route("/evaluar", methods=["POST"])
def evaluar():

    global modelo
    global edad_min_global
    global edad_max_global

    if modelo is None:

        return jsonify({
            "error":
            "Primero cargue un Excel"
        })

    datos = request.get_json()

    edad = float(
        datos["edad"]
    )

    sexo = float(
        datos["sexo"]
    )

    edad_norm = (
        edad - edad_min_global
    ) / (
        edad_max_global -
        edad_min_global
    )

    prob = modelo.predict_proba(
        [[edad_norm, sexo]]
    )[0][1]

    z = (
        modelo.coef_[0][0]
        *
        edad_norm
        +
        modelo.coef_[0][1]
        *
        sexo
        +
        modelo.intercept_[0]
    )

    clase = (
        "ATENCIÓN TARDÍA"
        if prob >= 0.5
        else "ATENCIÓN EFICIENTE"
    )

    if prob >= 0.8:
        nivel = "ALTO"

    elif prob >= 0.5:
        nivel = "MODERADO"

    elif prob >= 0.3:
        nivel = "BAJO-MODERADO"

    else:
        nivel = "BAJO"

    interpretacion = (
        f"La neurona clasificó el caso como "
        f"{clase} con una probabilidad de "
        f"{prob*100:.2f}%. "
        f"Nivel de riesgo: {nivel}."
    )

    return jsonify({

        "edad_norm":
        round(edad_norm,4),

        "z":
        round(float(z),4),

        "sigmoide":
        round(float(prob),4),

        "probabilidad":
        round(float(prob*100),2),

        "clase":
        clase,

        "nivel":
        nivel,

        "interpretacion":
        interpretacion

    })


if __name__ == "__main__":
    app.run(debug=True)