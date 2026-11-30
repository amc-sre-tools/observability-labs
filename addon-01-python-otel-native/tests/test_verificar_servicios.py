"""Pruebas de verificar_servicios con un exportador de spans en memoria."""
from __future__ import annotations

import socket
import sys
from pathlib import Path

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verificar_servicios as vs  # noqa: E402


@pytest.fixture
def tracer_y_spans():
    """Tracer que guarda los spans en memoria para revisarlos."""
    exportador = InMemorySpanExporter()
    proveedor = TracerProvider()
    proveedor.add_span_processor(SimpleSpanProcessor(exportador))
    return proveedor.get_tracer("pruebas"), exportador


@pytest.fixture
def puerto_abierto():
    """Abre un puerto local que acepta conexiones durante la prueba."""
    servidor = socket.socket()
    servidor.bind(("127.0.0.1", 0))
    servidor.listen()
    yield servidor.getsockname()[1]
    servidor.close()


def puerto_cerrado() -> int:
    """Devuelve un puerto local que no tiene ningún proceso escuchando."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    puerto = s.getsockname()[1]
    s.close()
    return puerto


def test_servicio_que_responde_queda_ok(tracer_y_spans, puerto_abierto):
    tracer, exportador = tracer_y_spans
    servicio = vs.Servicio("prueba", "127.0.0.1", puerto_abierto)

    assert vs.verificar_servicio(servicio, tracer) is True
    span = exportador.get_finished_spans()[0]
    assert span.name == "verificar_servicio"
    assert span.attributes["resultado"] == "ok"
    assert span.attributes["servicio"] == "prueba"


def test_servicio_caido_marca_el_span_en_error(tracer_y_spans):
    tracer, exportador = tracer_y_spans
    servicio = vs.Servicio("caido", "127.0.0.1", puerto_cerrado())

    assert vs.verificar_servicio(servicio, tracer) is False
    span = exportador.get_finished_spans()[0]
    assert span.status.status_code == StatusCode.ERROR
    assert span.attributes["resultado"] == "error"
    assert any(e.name == "exception" for e in span.events)


def test_ejecutar_devuelve_1_si_algun_servicio_falla(puerto_abierto):
    inventario = [vs.Servicio("ok", "127.0.0.1", puerto_abierto),
                  vs.Servicio("caido", "127.0.0.1", puerto_cerrado())]
    assert vs.ejecutar(inventario) == 1


def test_ejecutar_devuelve_0_si_todos_responden(puerto_abierto):
    assert vs.ejecutar([vs.Servicio("ok", "127.0.0.1", puerto_abierto)]) == 0
