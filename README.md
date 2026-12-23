# NOC Alert Tracker (`NAT`)

Rastreador de alertas de un Centro de Operaciones de Red (NOC) desarrollado en Python. Permite ingerir alertas normalizando sus datos, deduplicar incidentes abiertos y cerrarlos únicamente con una nota técnica válida, todo respaldado por integración continua (**GitHub Actions**) y trazabilidad con **Jira**.

## ¿Cómo funciona?

La lógica principal vive en la clase `AlertTracker` (`src/alert_tracker.py`):

1. **Ingesta y validación (`ingest_alert`)**
   - Normaliza el código de sitio (`site_code`) eliminando espacios extremos y pasándolo a mayúsculas (ej. `" lim-site-01 "` → `"LIM-SITE-01"`).
   - Valida que el sitio, el tipo de alerta y la severidad sean válidos; si recibe datos inválidos o vacíos, lanza `ValueError`.
   - Asigna el tiempo de SLA según severidad (ej. `CRITICAL` → `15` minutos).

2. **Deduplicación automática**
   - Si ya existe una alerta abierta con el mismo sitio, tipo y severidad, **no crea un duplicado**: mantiene el mismo `alert_id` e incrementa el contador `occurrences`.

3. **Resolución y cierre auditado (`resolve_alert`)**
   - Exige una nota técnica no vacía (rechaza cadenas vacías o solo espacios con `ValueError`).
   - Recorta los espacios extremos de la nota y la almacena en `resolution_note`.
   - Cambia el estado de la alerta a `RESOLVED`.
   - Bloquea cierres duplicados lanzando `RuntimeError` si se intenta resolver una alerta ya cerrada.

## Requisitos y ejecución local

### Requisitos
- Python 3.x
- `pytest` (y dependencias listadas en `requirements.txt`, si existe)

### Pasos para hacerlo funcionar

1. **Clonar el repositorio y entrar a la carpeta:**
   ```powershell
   git clone [https://github.com/Palacios2606/noc-alert-tracker.git](https://github.com/Palacios2606/noc-alert-tracker.git)
   cd noc-alert-tracker




 


##EJEMPLO DE USO

 from src.alert_tracker import AlertTracker

tracker = AlertTracker()

# 1. Ingesta y normalización
alerta = tracker.ingest_alert(" lim-site-01 ", "SITE_DOWN", "CRITICAL")
print(alerta.site_code)    # LIM-SITE-01
print(alerta.sla_minutes)  # 15

# 2. Deduplicación de alerta abierta (mismo sitio, tipo y severidad)
duplicada = tracker.ingest_alert("LIM-SITE-01", "SITE_DOWN", "CRITICAL")
print(alerta.alert_id == duplicada.alert_id)  # True
print(duplicada.occurrences)                  # 2

# 3. Validación de error ante payload inválido
try:
    tracker.ingest_alert("", "SITE_DOWN", "INVALID")
except ValueError:
    print("Payload inválido rechazado correctamente.")

# 4. Resolución exigiendo nota técnica no vacía
try:
    tracker.resolve_alert(alerta.alert_id, "   ")
except ValueError:
    print("Nota vacía rechazada correctamente.")

resuelta = tracker.resolve_alert(alerta.alert_id, "  Enlace restablecido en router  ")
print(resuelta.status)           # RESOLVED
print(resuelta.resolution_note)  # Enlace restablecido en router

# 5. Bloqueo de doble cierre
try:
    tracker.resolve_alert(alerta.alert_id, "Segundo intento")
except RuntimeError:
    print("Cierre duplicado bloqueado correctamente.")