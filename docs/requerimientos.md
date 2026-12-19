# Requerimientos — NOC Alert Tracker (NAT)

- Severidades válidas: `CRITICAL` (SLA 15 min), `MAJOR` (SLA 60 min), `MINOR` (SLA 240 min).
- Deduplicación de alertas `OPEN` por `(site_code, alert_type)` incrementando `occurrences`.
- Cierre obligatorio con nota técnica no vacía.
- Normalización de entrada: `site_code`, `alert_type` y `severity` se convierten a mayúsculas sin espacios extremos al ingresar.
