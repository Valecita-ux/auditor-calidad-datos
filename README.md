# Auditor de Calidad de Datos — Laboratorio de Carbonato de Litio (QA/QC)

Proyecto práctico de **QA/QC y Calidad de Datos** con Python, SQL (SQLite) y Power BI.

## Caso

El laboratorio de una planta ficticia de **carbonato de litio (Li₂CO₃)** analiza muestras de cada lote. El objetivo es auditar dos cosas por separado:

1. **Confiabilidad de los datos** (errores de carga, duplicados, faltantes, fechas inválidas, rangos imposibles e inconsistencias en el estado registrado).
2. **Cumplimiento del producto** (muestras válidas fuera de especificación / OOS).

> **Nota:** Los datos y límites de especificación son ficticios y se usan únicamente para practicar.

## Estructura del proyecto

```text
Auditor de calidad de datos/
├── data/
│   ├── muestras_litio.csv       # Dataset simulado (3.045 filas, 3.000 IDs únicos)
│   └── errores_inyectados.csv   # Archivo de control con los 330 errores inyectados
├── docs/
│   └── reglas_calidad.md        # Diccionario de datos, reglas R1–R6 y casos de borde
├── .gitignore
└── README.md
```

*(A medida que avancemos se sumarán `src/` para Python, `sql/` para SQLite y `powerbi/` para el tablero.)*

## Hoja de ruta

- [x] **Paso 1:** Generar dataset con errores intencionales y documentar reglas de calidad (`R1`–`R6`).
- [ ] **Paso 2:** Cerrar reglas finales y crear script validador en Python (`pandas` + `matplotlib`).
- [ ] **Paso 3:** Cargar datos en SQLite y cruzar resultados con consultas SQL.
- [ ] **Paso 4:** Armar tablero en Power BI (tasa de error, Pareto de fallas, evolución por equipo y turno).
- [ ] **Paso 5:** Completar hallazgos y recomendaciones en este README y publicar en GitHub.
