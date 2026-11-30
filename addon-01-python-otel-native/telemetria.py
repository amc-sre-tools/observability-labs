"""Configuración de OpenTelemetry para scripts de automatización de TI.

Arma una sola vez los proveedores de trazas, métricas y logs y los exporta
por OTLP/HTTP a Grafana Cloud. El endpoint y el token se leen de las
variables de entorno estándar de OpenTelemetry, nunca del código:

    OTEL_SERVICE_NAME, OTEL_EXPORTER_OTLP_ENDPOINT,
    OTEL_EXPORTER_OTLP_HEADERS, OTEL_EXPORTER_OTLP_PROTOCOL

Ejemplo:
    >>> proveedores = iniciar()
    >>> # ... lógica del script ...
    >>> cerrar(proveedores)
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

FORMATO_CONSOLA = "%(asctime)s %(levelname)-5s [trace_id=%(trace_id)s] %(message)s"


@dataclass
class Proveedores:
    """Proveedores de OpenTelemetry que se deben cerrar al terminar.

    Attributes:
        trazas: Proveedor de trazas (spans).
        metricas: Proveedor de métricas (contadores e histogramas).
        logs: Proveedor de logs exportados por OTLP.
    """

    trazas: TracerProvider
    metricas: MeterProvider
    logs: LoggerProvider


class FiltroTraceId(logging.Filter):
    """Agrega el trace_id de la ejecución activa a cada línea de log local.

    Permite copiar el trace_id de la consola y buscar la traza en Grafana.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        """Añade el atributo trace_id al registro y lo deja pasar.

        Args:
            record: Registro de log que se va a escribir.

        Returns:
            Siempre True: el filtro no descarta registros.
        """
        contexto = trace.get_current_span().get_span_context()
        record.trace_id = format(contexto.trace_id, "032x") if contexto.is_valid else "-"
        return True


def iniciar() -> Proveedores:
    """Configura trazas, métricas y logs con exportación OTLP.

    Toma el nombre del servicio de OTEL_SERVICE_NAME. Si Grafana Cloud no
    responde, el SDK registra el error y el script sigue: la telemetría
    nunca detiene la automatización.

    Returns:
        Los tres proveedores, para cerrarlos con cerrar().
    """
    recurso = Resource.create()

    trazas = TracerProvider(resource=recurso)
    trazas.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(trazas)

    metricas = MeterProvider(
        resource=recurso,
        metric_readers=[PeriodicExportingMetricReader(OTLPMetricExporter())],
    )
    metrics.set_meter_provider(metricas)

    logs = LoggerProvider(resource=recurso)
    logs.add_log_record_processor(BatchLogRecordProcessor(OTLPLogExporter()))

    raiz = logging.getLogger()
    raiz.setLevel(logging.INFO)
    raiz.addHandler(LoggingHandler(logger_provider=logs))
    consola = logging.StreamHandler()
    consola.addFilter(FiltroTraceId())
    consola.setFormatter(logging.Formatter(FORMATO_CONSOLA, "%H:%M:%S"))
    raiz.addHandler(consola)
    return Proveedores(trazas, metricas, logs)


def cerrar(proveedores: Proveedores) -> None:
    """Envía los datos pendientes y libera los proveedores.

    Args:
        proveedores: Lo que devolvió iniciar().
    """
    proveedores.trazas.shutdown()
    proveedores.metricas.shutdown()
    proveedores.logs.shutdown()
