# Reglas de Calidad — Auditoría de Laboratorio de Carbonato de Litio (Li₂CO₃)

> **Nota:** Los límites y datos de este proyecto son ficticios y están pensados para practicar QA/QC con Python, SQL (SQLite) y Power BI. No corresponden a una norma industrial real.

## 1. Dataset del proyecto

- **Generador reproducible:** [generar_datos.py](../generar_datos.py) (`random.seed(42)`).
- **Dataset principal:** [muestras_litio.csv](../muestras_litio.csv) — **3.000 registros**, 11 columnas, codificación `utf-8-sig`, separador `,`, punto decimal `.`, fechas ISO `YYYY-MM-DD`.
- **Rango de fechas (`fecha_muestreo`):** `2026-01-01` a `2026-11-26`.
- **Errores inyectados:** **150 registros** (`5,0 %`, **25 por cada tipo** de error, sin superposición entre tipos).

### Diccionario de columnas

| Columna | Tipo | Descripción | Valores esperados |
| --- | --- | --- | --- |
| `id_muestra` | Texto | Identificador único de muestra | `M-00001` … `M-03000` |
| `lote` | Texto | Código de lote de producción | `L-0001` … `L-0300` |
| `fecha_muestreo` | Fecha | Fecha de toma de muestra | `YYYY-MM-DD`, ≤ fecha de hoy |
| `fecha_analisis` | Fecha | Fecha de análisis en laboratorio | `YYYY-MM-DD`, ≥ `fecha_muestreo` y ≤ fecha de hoy |
| `turno` | Categoría | Turno operativo | `Mañana`, `Tarde`, `Noche` |
| `equipo` | Categoría | Equipo de laboratorio | `EQ-01`, `EQ-02`, `EQ-03` |
| `analista` | Categoría | Analista responsable | `A01`, `A02`, `A03`, `A04` |
| `pureza_pct` | Decimal | Pureza de Li₂CO₃ (%) | Entre `0` y `100` |
| `humedad_pct` | Decimal | Humedad (%) | Entre `0` y `100` |
| `sodio_ppm` | Entero | Contenido de sodio (ppm) | `>= 0` |
| `estado` | Categoría | Estado registrado del lote/muestra | `Aprobado` o `Rechazado` |

---

## 2. Dos conceptos clave en QA/QC

Antes de programar conviene separar dos tipos de hallazgos:

1. **Calidad de datos (confiabilidad del registro):** el dato está duplicado, incompleto, con fecha inválida, fuera de rango físico o con el estado mal asignado (`R1`, `R2`, `R3`, `R4`, `R6`).
2. **Calidad de producto (OOS — fuera de especificación):** el dato es válido y confiable, pero la muestra no cumple los límites técnicos (`R5`) y quedó bien registrada como `Rechazado`. No es un error de carga; es un **rechazo legítimo de calidad de producto**.

---

## 3. Reglas de calidad (v1)

| Código | Tipo | Regla | Condición de falla | Errores inyectados |
| --- | --- | --- | --- | ---: |
| `R1_ID_DUPLICADO` | Calidad de datos | El `id_muestra` no se repite. | El mismo `id_muestra` aparece más de una vez. | 25 |
| `R2_FALTANTE_OBLIGATORIO` | Calidad de datos | No faltan `lote`, fechas ni resultados. | Vacío/nulo en `lote` (9), `fecha_analisis` (8), `pureza_pct` (8) u otro campo obligatorio (`fecha_muestreo`, `humedad_pct`, `sodio_ppm`). | 25 |
| `R3_FECHA_INVALIDA` | Calidad de datos | `fecha_analisis` no es anterior a `fecha_muestreo` ni está en el futuro. | `fecha_analisis < fecha_muestreo` (25) o fecha posterior a la fecha de auditoría (0 en este dataset). | 25 |
| `R4_RANGO_INVALIDO` | Calidad de datos | Porcentajes en `[0, 100]` y sodio no negativo. | `humedad_pct = 135.0` (25) o `sodio_ppm = -20` (25). | 50 |
| `R5_FUERA_ESPECIFICACION` | Calidad de producto | Especificación para aprobar: `pureza_pct >= 99.5`, `humedad_pct <= 0.5`, `sodio_ppm <= 500`. | Muestra con resultados válidos que incumple al menos uno de los tres límites. | 235 (OOS legítimos) |
| `R6_ESTADO_INCONSISTENTE` | Calidad de datos | El `estado` coincide con lo que dicen los resultados (`R5`). | Solo evaluable cuando los 3 resultados existen y cumplen `R4`. Falla si `estado != esperado` (`Aprobado` vs `Rechazado`). | 25 |

### Notas técnicas para Python y SQL

- **Cómo contar `R1_ID_DUPLICADO`:** `duplicated(keep='first')` devuelve **25** filas repetidas (coincide 1:1 con los errores inyectados). Con `keep=False` devuelve **50** filas (los 25 pares completos, útil para inspección).
- **Interacción `R2`/`R4` → `R6`:** si falta `pureza_pct` o `humedad_pct`/`sodio_ppm` están fuera de rango físico, no se evalúa `R6` (evita falsos positivos).
- **Lectura del CSV:** usar `encoding="utf-8-sig"` en Python (`pandas.read_csv`).

---

## 4. Patrón oculto para el análisis en Python y Power BI

- A partir del día 200 (fines de julio de 2026), el equipo **`EQ-03`** comienza a descalibrarse y su `pureza_pct` promedio cae progresivamente (`99,651 %` antes del `2026-07-20` vs `99,520 %` después).
