# AddOn 1 · Automatización Python con observabilidad nativa

Script de verificación de servicios (conexión TCP a cada host y puerto del inventario) que nace observable: cada ejecución queda en Grafana Cloud como una traza con un span por servicio, un contador de ejecuciones por resultado, un histograma de duración y logs con el trace_id.

| Archivo | Qué hace |
| --- | --- |
| `telemetria.py` | Arma una sola vez los proveedores de trazas, métricas y logs y los exporta por OTLP/HTTP |
| `verificar_servicios.py` | Recorre el inventario, verifica cada servicio en su propio span y registra el resultado |
| `tests/` | Pruebas con un exportador de spans en memoria y puertos locales |

## Requisitos

- Python 3.10 o superior.
- Una cuenta de Grafana Cloud (la gratuita sirve) con los valores de la tarjeta OpenTelemetry de tu stack.

## Descargar el código

El repositorio es público: no necesitas cuenta de GitHub para descargarlo.

| Opción | Cómo | Cuándo |
| --- | --- | --- |
| Clonar con Git | `git clone https://github.com/amc-sre-tools/observability-labs.git` y luego `cd observability-labs/addon-01-python-otel-native` | Quieres recibir actualizaciones con `git pull` |
| Descargar ZIP | En https://github.com/amc-sre-tools/observability-labs pulsa **Code** y luego **Download ZIP**; descomprime y abre la carpeta `addon-01-python-otel-native` | No tienes Git o solo quieres copiar los archivos |
| Copiar un archivo | Abre el archivo en GitHub y usa el botón **Copy raw file** o **Download raw file** | Necesitas una sola pieza para tu script |

## Preparar el entorno y ejecutar

Guía completa para Windows, Linux y macOS, con `python -m venv` o con `uv`: [docs/entorno-python.md](../docs/entorno-python.md). Resumen:

| Paso | Windows (PowerShell) | Linux y macOS |
| --- | --- | --- |
| Crear el entorno con venv | `py -m venv .venv` | `python3 -m venv .venv` |
| Crear el entorno con uv | `uv venv` | `uv venv` |
| Activar | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Instalar (venv) | `python -m pip install -r requirements.txt` | `python -m pip install -r requirements.txt` |
| Instalar (uv) | `uv pip install -r requirements.txt` | `uv pip install -r requirements.txt` |

Configura las variables con los valores de la tarjeta OpenTelemetry de tu stack de Grafana Cloud (nombres en `.env.example`):

```powershell
# Windows (PowerShell)
$env:OTEL_SERVICE_NAME = "verificador-<tu-plataforma>"
$env:OTEL_EXPORTER_OTLP_ENDPOINT = "<endpoint de la tarjeta OpenTelemetry, termina en /otlp>"
$env:OTEL_EXPORTER_OTLP_HEADERS = "Authorization=Basic <credenciales en base64>"
$env:OTEL_EXPORTER_OTLP_PROTOCOL = "http/protobuf"
python verificar_servicios.py
```

```bash
# Linux y macOS
export OTEL_SERVICE_NAME="verificador-<tu-plataforma>"
export OTEL_EXPORTER_OTLP_ENDPOINT="<endpoint de la tarjeta OpenTelemetry, termina en /otlp>"
export OTEL_EXPORTER_OTLP_HEADERS="Authorization=Basic <credenciales en base64>"
export OTEL_EXPORTER_OTLP_PROTOCOL="http/protobuf"
python verificar_servicios.py
```

Con uv puedes ejecutar sin activar el entorno: `uv run python verificar_servicios.py`.

Antes de ejecutar, cambia `INVENTARIO` en `verificar_servicios.py` por los servicios de tu plataforma o de un ambiente de pruebas.

## Salida esperada

Un servicio no responde (identificadores ilustrativos):

```text
06:30:01 INFO  [trace_id=3f1c0a9be27d4c55a1e0b6f2d9c84e17] OK listener-oracle en db-prd-01:1521
06:30:01 INFO  [trace_id=3f1c0a9be27d4c55a1e0b6f2d9c84e17] OK weblogic-admin en wls-prd-01:7001
06:30:04 ERROR [trace_id=3f1c0a9be27d4c55a1e0b6f2d9c84e17] FALLA sqlserver en sql-prd-01:1433: TimeoutError
06:30:04 INFO  [trace_id=3f1c0a9be27d4c55a1e0b6f2d9c84e17] Fin: 2 de 3 servicios OK en 3.4 s
```

Código de salida: `0` si todos responden, `1` si alguno falla.

En Grafana Cloud:

| Pregunta | Consulta PromQL |
| --- | --- |
| Ejecuciones con falla en 28 días | `sum(increase(automatizacion_ejecuciones_total{resultado="error"}[28d]))` |
| SLI: porcentaje de ejecuciones exitosas | `sum(increase(automatizacion_ejecuciones_total{resultado="ok"}[28d])) / sum(increase(automatizacion_ejecuciones_total[28d]))` |
| Duración en el percentil 95 | `histogram_quantile(0.95, sum by (le) (rate(automatizacion_duracion_seconds_bucket[1d])))` |

## Pruebas y calidad

```bash
python -m pip install -r requirements-dev.txt   # o: uv pip install -r requirements-dev.txt
python -m pytest
ruff check ..
```

## Buenas prácticas que sigue el código

- Nombre de span por acción (`verificar_servicio`); el host va en un atributo.
- Sin contraseñas, cadenas de conexión ni datos personales en atributos o logs.
- Si Grafana Cloud no responde, el script sigue: la telemetría nunca detiene la automatización.
- El SDK de logs de OpenTelemetry para Python está en desarrollo (módulos `_logs`): las versiones quedan fijadas en `requirements.txt`.

## Referencias

- [OpenTelemetry Python: Instrumentation](https://opentelemetry.io/docs/languages/python/instrumentation/) y [Exporters](https://opentelemetry.io/docs/languages/python/exporters/).
- [Grafana: exportación directa o con collector](https://grafana.com/docs/learning-hub/intro-to-agent-observability/07-add-traces-and-metrics/32-direct-export-or-a-collector/).
- [PEP 257](https://peps.python.org/pep-0257/) y [guía de estilo de Google para Python](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings).
