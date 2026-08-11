from __future__ import annotations

import os


# Unit tests must never export traces using developer credentials from .env.
os.environ["LANGFUSE_TRACING_ENABLED"] = "false"
os.environ["OTEL_SDK_DISABLED"] = "true"
