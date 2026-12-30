# Auditor de Calidad de Datos — Laboratorio de Carbonato de Litio (QA/QC)

Proyecto práctico de **QA/QC y Calidad de Datos** con Python (`pandas`, `matplotlib`), diseñado para detectar errores de carga e inconsistencias en registros de laboratorio y detectar derivas de equipos a lo largo del tiempo.

## 1. El problema

El laboratorio de una planta ficticia de **carbonato de litio (Li₂CO₃)** analiza muestras de cada lote y registra sus resultados en una planilla CSV (`3.000` muestras entre enero y noviembre de 2026).

El objetivo de la auditoría es responder dos preguntas distintas:

1. **¿Los datos son confiables?** Detectar duplicados, campos vacíos, fechas incoherentes, valores físicamente imposibles y estados mal asignados.
2. **¿El producto cumple especificación?** Separar los rechazos legítimos de calidad de producto (**OOS**) y monitorear si algún equipo presenta deriva.

> **Nota:** Los datos y límites usados en este proyecto son ficticios y fueron creados únicamente para practicar.

## 2. Reglas de calidad auditadas

| Código | Tipo | Regla |
| --- | --- | --- |
| `R1` | Calidad de datos | El `id_muestra` no se repite. |
| `R2` | Calidad de datos | No faltan `lote`, `fecha_muestreo`, `fecha_analisis`, `pureza_pct`, `humedad_pct` ni `sodio_ppm`. |
| `R3` | Calidad de datos | `fecha_analisis` no es anterior a `fecha_muestreo` ni está en el futuro. |
| `R4` | Calidad de datos | `pureza_pct` y `humedad_pct` están entre `0` y `100`, y `sodio_ppm >= 0`. |
| `R5` | Calidad de producto | Para aprobar: `pureza_pct >= 99,5 %`, `humedad_pct <= 0,5 %` y `sodio_ppm <= 500 ppm`. |
| `R6` | Calidad de datos | El `estado` registrado (`Aprobado` / `Rechazado`) coincide con lo que indican los resultados válidos. |

*(El diccionario completo y las notas técnicas están en [docs/reglas_calidad.md](docs/reglas_calidad.md).)*

## 3. Resultados de la auditoría

Al ejecutar `auditar.py` sobre [muestras_litio.csv](muestras_litio.csv) (**3.000 registros**, con 150 errores puestos a propósito), se detectó el **100 %** de las fallas:

| Control | Filas detectadas | Observación |
| --- | ---: | --- |
| `Id repetido` | 50 | 25 pares de muestras (`keep=False` para revisar ambos registros) |
| `Datos faltantes` | 25 | `lote` (9), `fecha_analisis` (8), `pureza_pct` (8) |
| `Fecha incoherente` | 25 | `fecha_analisis` anterior a `fecha_muestreo` |
| `Valor imposible` | 50 | `humedad_pct = 135,0` (25) y `sodio_ppm = -20` (25) |
| `Estado incorrecto` | 25 | 2 falsos aprobados (críticos) y 23 falsos rechazados |

El script exporta **`reporte_errores.csv`** (**175 filas**, formato `;` y coma decimal `,`, UTF-8 con BOM) listo para abrir en Excel, filtrar por `motivo` y entregar al laboratorio para corrección.

## 4. Hallazgos clave

### a) Falsos aprobados y falsos rechazados (`R6`)
Dentro de las 25 inconsistencias de estado se identificaron **dos casos críticos** (lotes aprobados por debajo del mínimo de pureza de `99,5 %`):

| `id_muestra` | `lote` | `fecha_muestreo` | `equipo` | `pureza_pct` | `humedad_pct` | `sodio_ppm` | `estado` |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| `M-02820` | `L-0282` | `2026-11-07` | `EQ-01` | `99,486` | `0,418` | `435` | `Aprobado` |
| `M-02856` | `L-0286` | `2026-11-11` | `EQ-03` | `99,485` | `0,334` | `260` | `Aprobado` |

Los otros **23 registros** son falsos rechazados (muestras en especificación marcadas como `Rechazado`).

### b) Deriva de calibración en el equipo `EQ-03`

![Pureza promedio mensual por equipo](tendencia_equipos.png)

- `EQ-01` y `EQ-02` se mantienen estables alrededor de **99,65 %** durante todo el año.
- **`EQ-03`** muestra una caída sostenida desde agosto (**99,604 %** → **99,533 %** en septiembre → **99,470 %** en octubre → **99,414 %** en noviembre), quedando por debajo del límite mínimo de `99,5 %` desde octubre.
- Entre muestras evaluables con todos los campos obligatorios completos (`2.925` registros), **`EQ-03` concentró 175 rechazos sobre 937 muestras (18,7 %)**, frente a `33 / 1.018` (**3,2 %**) en `EQ-02` y `26 / 970` (**2,7 %**) en `EQ-01`.
- Entre agosto y noviembre, `EQ-03` acumuló **161 muestras rechazadas sobre 351 (45,9 %)**.

## 5. Recomendaciones

1. **Verificar calibración de `EQ-03`** y ejecutar patrones de control de rutina para detectar derivas antes de que superen el límite de especificación.
2. **Revisar / re-analizar las muestras rechazadas por `EQ-03` desde agosto** (en especial las cercanas a `99,5 %`), ya que parte de los rechazos podría deberse al desvío del equipo y no al producto.
3. **Automatizar el cálculo del campo `estado`** en el sistema de laboratorio para eliminar errores manuales como los 2 falsos aprobados y 23 falsos rechazados.
4. **Incorporar validaciones en la carga de datos:** `id_muestra` único, campos obligatorios no vacíos, `fecha_analisis >= fecha_muestreo` (y no futura), porcentajes en `[0, 100]` y `sodio_ppm >= 0`.
5. **Investigar los dos lotes con falso aprobado** (`L-0282` y `L-0286`) según el procedimiento de desvíos de calidad.

## 6. Estructura del proyecto

```text
auditor-calidad-datos/
├── generar_datos.py        # Generador reproducible del dataset (seed=42)
├── muestras_litio.csv      # Dataset simulado (3.000 muestras, 150 errores)
├── auditar.py              # Script de validación, gráfico y exportación del reporte
├── reporte_errores.csv     # Salida para el laboratorio (175 filas con motivo)
├── tendencia_equipos.png   # Gráfico de pureza promedio mensual por equipo
├── docs/
│   └── reglas_calidad.md   # Diccionario de datos y reglas R1–R6
├── .gitignore
└── README.md
```

## 7. Cómo ejecutarlo

```bash
python -m pip install pandas matplotlib
python generar_datos.py
python auditar.py
```

## 8. Próximos pasos (hoja de ruta)

- [x] **Paso 1:** Generar dataset con errores intencionales (`generar_datos.py`) y documentar reglas (`R1`–`R6`).
- [x] **Paso 2:** Auditar con Python (`pandas` + `matplotlib`), exportar `reporte_errores.csv` y graficar la deriva de `EQ-03`.
- [ ] **Paso 3:** Cargar los datos en SQLite y cruzar los controles con consultas SQL.
- [ ] **Paso 4:** Armar tablero interactivo en Power BI (tasa de error, Pareto de fallas y evolución por equipo/turno).
