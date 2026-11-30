"""Verifica que los servicios críticos de la plataforma acepten conexiones.

Recorre un inventario de servicios (host y puerto), intenta una conexión
TCP a cada uno y deja la ejecución observable en Grafana: una traza con un
span por servicio, un contador de ejecuciones por resultado, un histograma
de duración y logs con el trace_id.

Uso:
    py verificar_servicios.py

Códigos de salida:
    0: todos los servicios responden.
    1: al menos un servicio no responde.
"""
from __future__ import annotations

import logging
import socket
import sys
import time
from dataclasses import dataclass

from opentelemetry import metrics, trace
from opentelemetry.trace import Status, StatusCode

import telemetria

ALCANCE = "seti.prime.automatizacion"
TIEMPO_ESPERA_S = 3.0

log = logging.getLogger("verificador")


@dataclass(frozen=True)
class Servicio:
    """Servicio que se verifica.

    Attributes:
        nombre: Nombre corto del servicio, por ejemplo listener-oracle.
        host: Nombre o IP del servidor, sin credenciales.
        puerto: Puerto TCP en el que escucha el servicio.
    """

    nombre: str
    host: str
    puerto: int


INVENTARIO = [
    Servicio("listener-oracle", "db-prd-01", 1521),
    Servicio("weblogic-admin", "wls-prd-01", 7001),
    Servicio("sqlserver", "sql-prd-01", 1433),
]


def verificar_servicio(servicio: Servicio, tracer: trace.Tracer) -> bool:
    """Intenta una conexión TCP al servicio dentro de su propio span.

    Args:
        servicio: Servicio del inventario que se verifica.
        tracer: Tracer de OpenTelemetry con el que se crea el span.

    Returns:
        True si el servicio aceptó la conexión, False si no respondió.

    Raises:
        No lanza excepciones: los errores de red se registran en el span
        y en el log, y la función devuelve False para seguir con el resto.
    """
    with tracer.start_as_current_span("verificar_servicio") as span:
        span.set_attribute("servicio", servicio.nombre)
        span.set_attribute("host", servicio.host)
        span.set_attribute("puerto", servicio.puerto)
        try:
            with socket.create_connection((servicio.host, servicio.puerto), TIEMPO_ESPERA_S):
                log.info("OK %s en %s:%s", servicio.nombre, servicio.host, servicio.puerto)
                span.set_attribute("resultado", "ok")
                return True
        except OSError as error:
            span.record_exception(error)
            span.set_status(Status(StatusCode.ERROR, type(error).__name__))
            span.set_attribute("resultado", "error")
            log.error("FALLA %s en %s:%s: %s", servicio.nombre, servicio.host,
                      servicio.puerto, type(error).__name__)
            return False


def ejecutar(inventario: list[Servicio]) -> int:
    """Verifica todo el inventario y registra el resultado de la ejecución.

    Args:
        inventario: Servicios que se van a verificar.

    Returns:
        Código de salida: 0 si todos responden, 1 si alguno falla.
    """
    tracer = trace.get_tracer(ALCANCE)
    meter = metrics.get_meter(ALCANCE)
    ejecuciones = meter.create_counter(
        "automatizacion.ejecuciones", unit="1", description="Ejecuciones por resultado")
    duracion = meter.create_histogram(
        "automatizacion.duracion", unit="s", description="Duración de cada ejecución")

    inicio = time.monotonic()
    with tracer.start_as_current_span("ejecucion") as raiz:
        raiz.set_attribute("servicios.total", len(inventario))
        fallas = [s.nombre for s in inventario if not verificar_servicio(s, tracer)]
        resultado = "error" if fallas else "ok"
        raiz.set_attribute("servicios.con_falla", len(fallas))
        if fallas:
            raiz.set_status(Status(StatusCode.ERROR, "servicios sin respuesta"))
        segundos = time.monotonic() - inicio
        log.info("Fin: %s de %s servicios OK en %.1f s", len(inventario) - len(fallas),
                 len(inventario), segundos)
    ejecuciones.add(1, {"automatizacion": "verificar_servicios", "resultado": resultado})
    duracion.record(segundos, {"automatizacion": "verificar_servicios", "resultado": resultado})
    return 1 if fallas else 0


if __name__ == "__main__":
    proveedores = telemetria.iniciar()
    try:
        codigo = ejecutar(INVENTARIO)
    finally:
        telemetria.cerrar(proveedores)
    sys.exit(codigo)
