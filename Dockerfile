# Multi-stage container for physics-engine: pure-Python wheel builder + full runtime with ffmpeg & PySide6 offscreen.

FROM python:3.11-slim AS builder
WORKDIR /src
COPY pyproject.toml README.md ./
COPY mathematics ./mathematics
COPY physics ./physics
COPY simulation ./simulation
COPY physics_engine ./physics_engine
COPY viz ./viz
COPY worlds ./worlds
COPY web ./web
COPY tools/build_wheel.py ./tools/build_wheel.py
RUN pip install --no-cache-dir build setuptools wheel && python tools/build_wheel.py --outdir /wheels

FROM python:3.11-slim AS runtime
ENV PYTHONUNBUFFERED=1 \
    QT_QPA_PLATFORM=offscreen \
    PYTHONDONTWRITEBYTECODE=1 \
    PHYSICS_ENGINE_ROOT=/app \
    PHYSICS_ENGINE_WORLDS_DIR=/app/worlds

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
