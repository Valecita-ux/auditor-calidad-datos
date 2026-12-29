import csv
import random
from datetime import date, timedelta

random.seed(42)  # siempre genera los mismos datos
filas = []
inicio = date(2026, 1, 1)

for i in range(3000):
    dia = i * 330 // 3000
    muestreo = inicio + timedelta(days=dia)
    equipo = random.choice(["EQ-01", "EQ-02", "EQ-03"])
    pureza = random.gauss(99.65, 0.07)
    if equipo == "EQ-03" and dia > 200:   # equipo que se descalibra
        pureza -= (dia - 200) * 0.002
    fila = {
        "id_muestra": f"M-{i + 1:05d}",
        "lote": f"L-{i // 10 + 1:04d}",
        "fecha_muestreo": muestreo.isoformat(),
        "fecha_analisis": (muestreo + timedelta(days=random.randint(0, 2))).isoformat(),
        "turno": random.choice(["Mañana", "Tarde", "Noche"]),
        "equipo": equipo,
        "analista": random.choice(["A01", "A02", "A03", "A04"]),
        "pureza_pct": round(pureza, 3),
        "humedad_pct": round(random.gauss(0.35, 0.06), 3),
        "sodio_ppm": round(random.gauss(350, 60)),
    }
    cumple = (fila["pureza_pct"] >= 99.5 and fila["humedad_pct"] <= 0.5
              and fila["sodio_ppm"] <= 500)
    fila["estado"] = "Aprobado" if cumple else "Rechazado"
    filas.append(fila)

# Errores puestos a propósito
malas = random.sample(range(1, 3000), 150)
for n, i in enumerate(malas):
    f = filas[i]
    tipo = n % 6
    if tipo == 0:
        f["id_muestra"] = filas[i - 1]["id_muestra"]
    elif tipo == 1:
        f[random.choice(["lote", "fecha_analisis", "pureza_pct"])] = ""
    elif tipo == 2:
        f["fecha_analisis"] = (date.fromisoformat(f["fecha_muestreo"]) - timedelta(days=3)).isoformat()
    elif tipo == 3:
        f["humedad_pct"] = 135.0
    elif tipo == 4:
        f["sodio_ppm"] = -20
    else:
        f["estado"] = "Rechazado" if f["estado"] == "Aprobado" else "Aprobado"

with open("muestras_litio.csv", "w", newline="", encoding="utf-8-sig") as archivo:
    escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
    escritor.writeheader()
    escritor.writerows(filas)

print(f"Listo: muestras_litio.csv con {len(filas)} registros")
