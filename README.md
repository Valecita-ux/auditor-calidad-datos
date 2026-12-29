# Auditor de Calidad de Datos — Laboratorio de Carbonato de Litio (QA/QC)

Proyecto práctico de **QA/QC y Calidad de Datos** con Python (`pandas`, `matplotlib`), SQL (SQLite) y Power BI.

## Caso

El laboratorio de una planta ficticia de **carbonato de litio (Li₂CO₃)** analiza muestras de cada lote. El objetivo es auditar dos cosas por separado:

1. **Confiabilidad de los datos** (duplicados, faltantes, fechas inválidas, rangos imposibles e inconsistencias en el estado registrado).
2. **Cumplimiento del producto** (muestras válidas fuera de especificación / OOS) y detección de deriva en equipos.

> **Nota:** Los datos y límites de especificación son ficticios y se usan únicamente para practicar.

## Estructura del proyecto

```text
auditor-calidad-datos/
├── generar_datos.py        # Generador reproducible del dataset (seed=42)
├── muestras_litio.csv      # Dataset simulado (3.000 muestras, 150 errores inyectados)
├── docs/
│   └── reglas_calidad.md   # Diccionario de columnas, reglas R1–R6 y notas técnicas
├── .gitignore
└── README.md
```

*(A medida que avancemos se sumarán el script de validación en Python, las consultas SQL en SQLite y el tablero en Power BI.)*

## Cómo regenerar el dataset

```bash
python -m pip install pandas matplotlib
python generar_datos.py
```

## Hoja de ruta

- [x] **Paso 1:** Generar dataset con errores intencionales (`generar_datos.py`) y documentar reglas de calidad (`R1`–`R6`).
- [ ] **Paso 2:** Crear script validador en Python (`pandas` + `matplotlib`) y verificar los 150 errores.
- [ ] **Paso 3:** Cargar datos en SQLite y cruzar resultados con consultas SQL.
- [ ] **Paso 4:** Armar tablero en Power BI (tasa de error, Pareto de fallas, evolución por equipo y turno).
- [ ] **Paso 5:** Completar hallazgos y recomendaciones en este README.
