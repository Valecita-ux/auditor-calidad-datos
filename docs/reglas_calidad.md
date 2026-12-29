# Reglas de Calidad — Auditoría de Laboratorio de Carbonato de Litio (Li₂CO₃)

> **Nota:** Los límites y datos de este proyecto son ficticios y están pensados para practicar QA/QC con Python, SQL (SQLite) y Power BI. No corresponden a una norma industrial real.

## 1. Contexto y archivos iniciales

- **Dataset principal:** [muestras_litio.csv](../data/muestras_litio.csv) — **3.045 filas** (`3.000` `id_muestra` únicos + `45` duplicados), formato UTF-8, separador `,`, punto decimal `.`, fechas ISO `YYYY-MM-DD`.
- **Archivo de control (answer key):** [errores_inyectados.csv](../data/errores_inyectados.csv) — lista de los **330 errores de datos** inyectados (en **315 filas**, ya que 15 tienen 2 errores simultáneos). Sirve para comprobar si tu script en Python y tus consultas SQL detectan el 100 % sin falsos positivos.
- **Fecha de corte para validar fechas futuras (R3):** `2026-12-29` (parametrizarla en Python/SQL para que el auditor siga dando el mismo resultado aunque se ejecute otro día).

### Diccionario de columnas

| Columna | Tipo | Descripción | Valores esperados |
| --- | --- | --- | --- |
| `id_muestra` | Texto | Identificador único de muestra | `M-00001` … `M-03000` |
| `lote` | Texto | Código de lote de producción | `L-2026-001` … `L-2026-250` |
| `fecha_muestreo` | Fecha | Fecha de toma de muestra | `YYYY-MM-DD`, ≤ fecha de corte |
| `fecha_analisis` | Fecha | Fecha de análisis en laboratorio | `YYYY-MM-DD`, ≥ `fecha_muestreo` y ≤ fecha de corte |
| `turno` | Categoría | Turno operativo | `Mañana`, `Tarde`, `Noche` |
| `equipo` | Categoría | Equipo de laboratorio | `ICP-01`, `ICP-02`, `ICP-03`, `TIT-01` |
| `analista` | Texto | Analista responsable | Nombre del analista |
| `pureza_pct` | Decimal | Pureza de Li₂CO₃ (%) | Entre `0` y `100` |
| `humedad_pct` | Decimal | Humedad (%) | Entre `0` y `100` |
| `sodio_ppm` | Entero/Decimal | Contenido de sodio (ppm) | `>= 0` |
| `estado` | Categoría | Estado registrado del lote/muestra | `aprobado` o `rechazado` |

---

## 2. Dos conceptos clave en QA/QC

Antes de programar conviene separar dos tipos de hallazgos:

1. **Calidad de datos (confiabilidad del registro):** el dato está mal cargado, incompleto, duplicado o es inconsistente (`R1`, `R2`, `R3`, `R4`, `R6`). **No podemos confiar en ese registro** para liberar producción ni calcular KPIs hasta corregirlo.
2. **Calidad de producto (OOS — fuera de especificación):** el dato es válido y confiable, pero la muestra no cumple límites técnicos (`R5`) y quedó bien registrada como `rechazado`. No es un error del laboratorio de datos; es un **rechazo legítimo de calidad de producto**.

> En cambio, si una muestra incumple `R5` y figura como `aprobado`, eso sí es un **error crítico de datos/liberación (`R6`)** (falso aprobado).

---

## 3. Reglas de calidad acordadas (v1)

| Código | Tipo | Regla | Condición de falla | Severidad |
| --- | --- | --- | --- | --- |
| `R1_ID_DUPLICADO` | Calidad de datos | El `id_muestra` no se repite. | El mismo `id_muestra` aparece más de una vez (exacto o con valores en conflicto). | Alta |
| `R2_FALTANTE_OBLIGATORIO` | Calidad de datos | No faltan `lote`, fechas ni resultados. | Valor nulo/vacío en `lote`, `fecha_muestreo`, `fecha_analisis`, `pureza_pct`, `humedad_pct` o `sodio_ppm`. | Alta |
| `R3_FECHA_ANALISIS_ANTERIOR` | Calidad de datos | `fecha_analisis` no es anterior a `fecha_muestreo`. | Ambas presentes y `fecha_analisis < fecha_muestreo`. | Media |
| `R3_FECHA_FUTURA` | Calidad de datos | Ninguna fecha está en el futuro. | `fecha_muestreo > fecha_corte` o `fecha_analisis > fecha_corte`. | Media |
| `R4_RANGO_INVALIDO` | Calidad de datos | Porcentajes en `[0, 100]` y sodio no negativo. | `pureza_pct < 0` o `> 100`; `humedad_pct < 0` o `> 100`; `sodio_ppm < 0`. | Alta |
| `R5_FUERA_ESPECIFICACION` | Calidad de producto | Especificación para aprobar: `pureza_pct >= 99.5`, `humedad_pct <= 0.5`, `sodio_ppm <= 500`. | Muestra con resultados válidos que incumple al menos uno de los tres límites. | Informativa / Proceso |
| `R6_ESTADO_INCONSISTENTE` | Calidad de datos | El `estado` coincide con lo que dicen los resultados (`R5`). | Solo evaluable si los 3 resultados existen y cumplen `R4`. Falla si `estado != esperado` (`aprobado` vs `rechazado`). | Crítica (falso aprobado) / Media (falso rechazo) |

### Detalles de borde ya definidos

1. **Cómo contar `R1_ID_DUPLICADO`:**
   - Si usás `duplicated(keep='first')`, obtenés **45** filas repetidas (coincide 1:1 con `errores_inyectados.csv`).
   - Si usás `duplicated(keep=False)`, obtenés **90** filas involucradas (los 45 pares completos, útil para revisar duplicados *con conflicto* y decidir cuál conservar).
2. **Evaluación múltiple por fila:** el auditor no debe detenerse en la primera regla que falla. Hay **15 filas con 2 errores simultáneos** para practicar la captura de *todos* los motivos.
3. **Interacción entre `R2`/`R4` y `R6`:** si falta un resultado o está fuera de rango físico, `R6` se marca como `NO_EVALUABLE` (no como inconsistente), evitando falsos positivos.

---

## 4. Puntos para confirmar juntos antes de programar (Python)

1. **¿Extendemos `R2` a las columnas de contexto?** Por ahora `R2` controla `lote`, fechas y resultados; ¿queremos validar también que no falten `id_muestra`, `turno`, `equipo`, `analista` y `estado`?
2. **¿Agregamos una regla de catálogo/formato?** Por ejemplo: `turno` en `{'Mañana', 'Tarde', 'Noche'}`, `estado` en `{'aprobado', 'rechazado'}` (sin espacios ni mayúsculas distintas), y formato regex para `id_muestra` / `lote`.
3. **¿Sumamos una regla operativa (opcional)?** Por ejemplo: `R7_PLAZO_ANALISIS` (alerta si `fecha_analisis - fecha_muestreo > 7 días`) o detección de outliers extremos.
4. **Prioridad de salida en Python:** ¿generamos `registros_validos.csv`, `registros_con_error.csv` (una fila por error, listo para Pareto en Power BI) y `resumen_auditoria.csv`?

---

## 5. Vista previa de la estrategia con Power BI (qué buscar)

Cuando armes el tablero, además de los KPIs generales, el dataset incluye **dos patrones reales de QA/QC** para investigar y contar en tu README:

- Comparación de **tasa de error de datos por `turno`**.
- Evolución mensual de **rechazos de producto (`R5`) por `equipo`**.
