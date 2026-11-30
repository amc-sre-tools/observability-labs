# observability-labs

Laboratorios de observabilidad para ingenieros de operaciones de TI: código listo para copiar, documentado y con pruebas. Forma parte de **amc-sre-tools**, una colección de repositorios por categoría (no un mega-repo).

| Laboratorio | Qué aprendes | Carpeta |
| --- | --- | --- |
| AddOn 1 · Automatización Python con observabilidad nativa | Instrumentar un script de automatización con el SDK de OpenTelemetry para Python: trazas con un span por paso, métricas de ejecuciones y duración, logs con trace_id, todo exportado por OTLP a Grafana Cloud | [`addon-01-python-otel-native`](addon-01-python-otel-native/) |

## Descargar

- Clonar: `git clone https://github.com/amc-sre-tools/observability-labs.git`
- Sin Git: en esta página pulsa **Code** y luego **Download ZIP**.

## Cómo usar este repositorio

1. Prepara Python y el entorno virtual en Windows, Linux o macOS, con `python -m venv` o con `uv`: [docs/entorno-python.md](docs/entorno-python.md).
2. Abre la carpeta del laboratorio y sigue su README.
3. Configura las variables de entorno a partir de `.env.example`. Los secretos nunca se guardan en el repositorio.

## Convenciones

- Python 3.10 o superior, probado en Windows (PowerShell) y Linux.
- Docstrings en estilo Google ([PEP 257](https://peps.python.org/pep-0257/)) en cada módulo, clase y función.
- Identificadores en español para que coincidan con el material de formación.
- Calidad: `ruff check .` y `pytest` en cada cambio (ver `.github/workflows/ci.yml`).

## Repositorios relacionados

- [automation-patterns-labs](https://github.com/amc-sre-tools/automation-patterns-labs): patrones de diseño y arquitectura simple para automatizaciones de TI (AddOn 2).

## Licencia

[MIT](LICENSE).
