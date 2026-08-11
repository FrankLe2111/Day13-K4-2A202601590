from __future__ import annotations

import logging
import os
from contextlib import contextmanager
from functools import wraps
from typing import Any

log = logging.getLogger(__name__)


class _DummyObservation:
    def __enter__(self):
        return self

    def __exit__(self, *_: Any) -> None:
        return None

    def update(self, **_: Any) -> None:
        return None


class _DummyClient:
    def start_as_current_span(self, **_: Any) -> _DummyObservation:
        return _DummyObservation()

    def start_as_current_generation(self, **_: Any) -> _DummyObservation:
        return _DummyObservation()

    def update_current_span(self, **_: Any) -> None:
        return None

    def update_current_trace(self, **_: Any) -> None:
        return None

    def update_current_generation(self, **_: Any) -> None:
        return None

    def get_current_trace_id(self) -> None:
        return None

    def flush(self) -> None:
        return None

try:
    from langfuse import get_client, observe

    LANGFUSE_SDK_AVAILABLE = True
except ImportError:  # pragma: no cover - chỉ dùng khi chưa cài requirements
    LANGFUSE_SDK_AVAILABLE = False

    def observe(*args: Any, **kwargs: Any):
        def decorator(func):
            return func

        return decorator

    def get_client():
        return _DummyClient()


def get_langfuse_client():
    return get_client() if tracing_enabled() else _DummyClient()


def observe_if_enabled(*args: Any, **kwargs: Any):
    """Apply the SDK decorator only when credentials were supplied explicitly."""
    sdk_decorator = observe(*args, **kwargs)

    def decorate(func):
        traced = sdk_decorator(func)

        @wraps(func)
        def call(*call_args: Any, **call_kwargs: Any):
            if tracing_enabled():
                return traced(*call_args, **call_kwargs)
            return func(*call_args, **call_kwargs)

        return call

    return decorate


class _LegacyObservation:
    def __init__(self, client: Any, *, generation: bool, initial: dict[str, Any]) -> None:
        self._client = client
        self._generation = generation
        self._initial = initial

    def __enter__(self):
        return self

    def __exit__(self, *_: Any) -> None:
        return None

    def update(self, **kwargs: Any) -> None:
        if self._generation and hasattr(self._client, "update_current_generation"):
            merged = {**self._initial, **kwargs}
            if self._initial.get("metadata") and kwargs.get("metadata"):
                merged["metadata"] = {
                    **self._initial["metadata"],
                    **kwargs["metadata"],
                }
            self._client.update_current_generation(**merged)


@contextmanager
def start_span(client: Any, **kwargs: Any):
    """Create a v3 span, with a tiny compatibility fallback for test doubles."""
    method = getattr(client, "start_as_current_span", None)
    if method is None:
        yield _LegacyObservation(client, generation=False, initial=kwargs)
        return
    with method(**kwargs) as observation:
        yield observation


@contextmanager
def start_generation(client: Any, **kwargs: Any):
    """Create a v3 generation, with a tiny compatibility fallback for test doubles."""
    method = getattr(client, "start_as_current_generation", None)
    if method is None:
        yield _LegacyObservation(client, generation=True, initial=kwargs)
        return
    with method(**kwargs) as observation:
        yield observation


def tracing_enabled() -> bool:
    return LANGFUSE_SDK_AVAILABLE and bool(
        os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY")
    )


def current_trace_id(client: Any | None = None) -> str | None:
    """Return the active Langfuse trace ID without making tracing required."""
    if not tracing_enabled():
        return None
    try:
        client = client or get_langfuse_client()
        method = getattr(client, "get_current_trace_id", None)
        return method() if method else None
    except Exception:  # SDK telemetry must never break the request path
        log.debug("Unable to read the active Langfuse trace ID", exc_info=True)
        return None


def flush_langfuse() -> None:
    """Flush buffered observations during application shutdown."""
    if not tracing_enabled():
        return
    try:
        get_langfuse_client().flush()
    except Exception:  # SDK telemetry must never break application shutdown
        log.warning("Unable to flush Langfuse observations", exc_info=True)
