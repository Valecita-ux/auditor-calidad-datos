import pandas as pd

df = pd.read_csv("muestras_litio.csv")
print("Registros:", len(df))

# Regla 1: el id de muestra no se repite
duplicados = df[df["id_muestra"].duplicated(keep=False)]
print("Filas con id repetido:", len(duplicados))

# Regla 2: no faltan lote, fechas ni resultados
obligatorias = ["lote", "fecha_muestreo", "fecha_analisis",
                "pureza_pct", "humedad_pct", "sodio_ppm"]
incompletas = df[df[obligatorias].isna().any(axis=1)]
print("Filas con datos faltantes:", len(incompletas))
print(incompletas.head())

# Regla 3: el análisis no es anterior al muestreo ni está en el futuro
muestreo = pd.to_datetime(df["fecha_muestreo"])
analisis = pd.to_datetime(df["fecha_analisis"])
mal_fecha = (analisis < muestreo) | (analisis > pd.Timestamp.today())
print("Filas con fechas incoherentes:", mal_fecha.sum())

# Regla 4: valores dentro de rangos posibles
fuera_rango = (
    (df["pureza_pct"] < 0) | (df["pureza_pct"] > 100)
    | (df["humedad_pct"] < 0) | (df["humedad_pct"] > 100)
    | (df["sodio_ppm"] < 0)
)
print("Filas con valores imposibles:", fuera_rango.sum())

# Reglas 5 y 6: el estado coincide con los resultados
cumple = (
    (df["pureza_pct"] >= 99.5)
    & (df["humedad_pct"] <= 0.5)
    & (df["sodio_ppm"] <= 500)
)
estado_esperado = cumple.map({True: "Aprobado", False: "Rechazado"})
evaluables = df[obligatorias].notna().all(axis=1) & ~fuera_rango
mal_estado = evaluables & (df["estado"] != estado_esperado)
print("Filas con estado incorrecto:", mal_estado.sum())

import matplotlib.pyplot as plt

# Pureza promedio por mes y equipo, sin datos imposibles
validos = df[~fuera_rango].dropna(subset=["pureza_pct"]).copy()
validos["mes"] = validos["fecha_muestreo"].str[:7]
tendencia = validos.pivot_table(index="mes", columns="equipo",
                                values="pureza_pct", aggfunc="mean")
print(tendencia.round(3))

tendencia.plot(marker="o", figsize=(10, 5))
plt.axhline(99.5, color="red", linestyle="--", label="Límite mínimo")
plt.title("Pureza promedio mensual por equipo")
plt.ylabel("Pureza (%)")
plt.legend()
plt.tight_layout()
plt.savefig("tendencia_equipos.png")
plt.show()


# Reporte de filas con error y su motivo
controles = {
    "Id repetido": df["id_muestra"].duplicated(keep=False),
    "Datos faltantes": df[obligatorias].isna().any(axis=1),
    "Fecha incoherente": mal_fecha,
    "Valor imposible": fuera_rango,
    "Estado incorrecto": mal_estado,
}

motivos = pd.Series("", index=df.index)
for nombre, falla in controles.items():
    motivos[falla] += nombre + "; "

reporte = df[motivos != ""].copy()
reporte["motivo"] = motivos[motivos != ""].str.rstrip("; ")
reporte.to_csv("reporte_errores.csv", index=False,
               sep=";", decimal=",", encoding="utf-8-sig")
print("Filas en el reporte:", len(reporte))