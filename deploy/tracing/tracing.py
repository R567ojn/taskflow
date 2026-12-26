"""OpenTelemetry tracing helper (opt-in; needs requirements-tracing.txt and a collector such as Tempo).
Used for TC 11.2. Kept out of src/ so the default image stays small."""

import logging
import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def configure(service_name: str = "taskflow") -> None:
    provider = TracerProvider(
        resource=Resource.create(
            {
                "service.name": service_name,
                "service.version": os.getenv("APP_VERSION", "dev"),
                "deployment.environment": os.getenv("ENVIRONMENT", "dev"),
            }
        )
    )
    provider.add_span_processor(
        BatchSpanProcessor(
            OTLPSpanExporter(
                endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://tempo:4317"),
                insecure=True,
            )
        )
    )
    trace.set_tracer_provider(provider)


class TraceContextFilter(logging.Filter):
    """Puts trace_id into every log record so logs join traces."""

    def filter(self, record):
        ctx = trace.get_current_span().get_span_context()
        record.trace_id = format(ctx.trace_id, "032x") if ctx.is_valid else "-"
        return True
