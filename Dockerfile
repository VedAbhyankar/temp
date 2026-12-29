# Multi-stage container for physics-engine: pure-Python wheel builder + full runtime with ffmpeg & PySide6 offscreen.

FROM python:3.11-slim AS builder
WORKDIR /src
COPY pyproject.toml README.md ./
COPY mathematics ./mathematics
COPY physics ./physics
COPY simulation ./simulation
COPY physics_engine ./physics_engine
RUN pip install --no-cache-dir build && python -m build --wheel --outdir /wheels

FROM python:3.11-slim AS runtime
ENV PYTHONUNBUFFERED=1 \
    QT_QPA_PLATFORM=offscreen \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      ffmpeg \
      libgl1 \
      libglib2.0-0 \
      libegl1 \
      libxkbcommon0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=builder /wheels/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm -f /tmp/*.whl

COPY worlds ./worlds
COPY web ./web
COPY tools ./tools
COPY viz ./viz

EXPOSE 8765
ENTRYPOINT ["world"]
CMD ["serve", "--host", "0.0.0.0", "--port", "8765"]
