"""
Observability setup for telemetry and tracing
"""

import logging
from typing import Optional

from opentelemetry import metrics, trace
from opentelemetry.exporter.gcp_trace import CloudTraceExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.gcp_monitoring import GoogleCloudMonitoringMetricReader
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

logger = logging.getLogger(__name__)


def setup_tracing(project_id: str, service_name: str) -> None:
    """
    Setup Google Cloud Tracing.

    Args:
        project_id: GCP project ID
        service_name: Service name for tracing
    """
    try:
        # Create Cloud Trace exporter
        trace_exporter = CloudTraceExporter(project_id=project_id)

        # Set up trace provider
        trace_provider = TracerProvider()
        trace_provider.add_span_processor(
            SimpleSpanProcessor(trace_exporter)
        )
        trace.set_tracer_provider(trace_provider)

        logger.info(f"Configured Cloud Tracing for {service_name}")
    except Exception as e:
        logger.error(f"Error setting up tracing: {e}")


def setup_metrics(project_id: str) -> None:
    """
    Setup Google Cloud Metrics.

    Args:
        project_id: GCP project ID
    """
    try:
        # Create metrics reader
        metric_reader = GoogleCloudMonitoringMetricReader(project_id=project_id)

        # Set up meter provider
        meter_provider = MeterProvider(metric_readers=[metric_reader])
        metrics.set_meter_provider(meter_provider)

        logger.info("Configured Cloud Metrics")
    except Exception as e:
        logger.error(f"Error setting up metrics: {e}")


def setup_fastapi_instrumentation() -> None:
    """Setup FastAPI instrumentation for automatic tracing."""
    try:
        FastAPIInstrumentor.instrument()
        logger.info("Instrumented FastAPI")
    except Exception as e:
        logger.error(f"Error instrumenting FastAPI: {e}")


def setup_database_instrumentation() -> None:
    """Setup SQLAlchemy instrumentation for database tracing."""
    try:
        SQLAlchemyInstrumentor().instrument()
        logger.info("Instrumented SQLAlchemy")
    except Exception as e:
        logger.error(f"Error instrumenting SQLAlchemy: {e}")


def setup_custom_metrics() -> dict:
    """
    Setup custom metrics for monitoring.

    Returns:
        Dictionary of custom meters
    """
    try:
        meter = metrics.get_meter("chatbot-mlops")

        custom_metrics = {
            "chat_requests": meter.create_counter(
                "chat_requests_total",
                description="Total chat requests processed",
            ),
            "chat_latency": meter.create_histogram(
                "chat_latency_seconds",
                description="Chat request latency in seconds",
            ),
            "chat_errors": meter.create_counter(
                "chat_errors_total",
                description="Total chat errors",
            ),
            "tokens_used": meter.create_counter(
                "tokens_used_total",
                description="Total tokens used",
            ),
        }

        logger.info("Created custom metrics")
        return custom_metrics
    except Exception as e:
        logger.error(f"Error setting up custom metrics: {e}")
        return {}
