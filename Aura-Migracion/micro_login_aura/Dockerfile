# Usar Python 3.13 slim como imagen base
FROM python:3.13-slim

# Establecer variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DJANGO_SETTINGS_MODULE=micro_login_aura.settings

# Establecer directorio de trabajo
WORKDIR /apps

# Instalar dependencias del sistema
RUN apt-get update \
    && apt-get install -y git --no-install-recommends \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar uv
RUN pip install uv

# Copiar archivos de dependencias
COPY pyproject.toml ./

# Instalar dependencias de Python
RUN uv lock --python=/usr/local/bin/python
RUN uv sync --python=/usr/local/bin/python --frozen

# Copiar código de la aplicación
COPY . .

# Crear usuario no-root para seguridad
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /apps
USER app

# Exponer puerto
EXPOSE 8000

# Comando por defecto
CMD ["uv", "run", "manage.py", "runserver", "0.0.0.0:8000"]
