### ─── Stage 1: builder con UV ─────────────────────────────────────
FROM python:3.12-slim AS builder
WORKDIR /app

# Instala compiladores
RUN apt-get update \
    && apt-get install -y --no-install-recommends git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# uv
RUN pip install --no-cache-dir uv

# Evita rutas heredadas de Windows para GDAL/GEOS
ENV GDAL_LIBRARY_PATH= \
    GEOS_LIBRARY_PATH=

# Crea el usuario 'app' para ownership
RUN groupadd -r app \
    && useradd -r -m -g app -d /home/app -s /bin/bash app

# 1) Cache de deps: sólo metadatos
COPY pyproject.toml uv.lock ./

# 2) Genera .venv con versiones lockeadas
RUN uv sync --locked

# 3) Limita chown/chmod solo al binario y scripts del venv
RUN chown -R app:app /app/.venv/bin \
    && chmod -R 755 /app/.venv/bin

# 4) Copia el resto del código e instala tu paquete
COPY . .
RUN uv sync


### ─── Stage 2: runtime ────────────────────────────────────
FROM python:3.12-slim-bookworm AS runtime
WORKDIR /app

# Libs necesarias en PRODUCCIÓN para Django GIS y Postgres
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    gdal-bin gdal-data libgdal-dev \
    libgeos-dev \
    proj-bin proj-data libproj-dev \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Asegurar que no queden rutas a DLLs de Windows
ENV GDAL_LIBRARY_PATH= \
    GEOS_LIBRARY_PATH=

# (Importante) Rutas de datos de GDAL y PROJ en Debian/Bookworm
ENV GDAL_DATA=/usr/share/gdal \
    PROJ_LIB=/usr/share/proj


# Crea el usuario 'app'
RUN groupadd -r app \
    && useradd -r -m -g app -d /home/app -s /bin/bash app

# 1) Copia el virtualenv ya preparado (con permisos correctos)
COPY --from=builder /app/.venv /app/.venv

# 2) Copia el binario uv al venv
COPY --from=builder /usr/local/bin/uv /app/.venv/bin/

# 3) Ajusta PATH y variables de entorno
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=micro_coverage_aura.settings.prod \
    XDG_CACHE_HOME="/home/app/.cache"

# 4) Copia código fuente con ownership y sin re-ejecutar instalación de deps
COPY --chown=app:app . .

USER app
EXPOSE 8000

# 5) Arranque usando uv desde el virtualenv
CMD ["uv", "run", "python", "manage.py", "runserver", "0.0.0.0:8000"]
