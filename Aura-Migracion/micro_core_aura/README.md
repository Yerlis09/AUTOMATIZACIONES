## Inicio

Instalar el paquete principal de configuracion de microservicios

```
pip install -e git+https://github.com/JRodriguezAmaris/microservice-aura-config.git
```

```
uv pip install git+https://github.com/JRodriguezAmaris/microservice-aura-config.git
```

En el archivo manage.py configurar el `DJANGO_SETTINGS_MODULE` de esta forma

```
DJANGO_SETTINGS_MODULE=config.settings.dev
```

Tambien se pueden extender las funcionalidades de el archivo `config.settings.dev` 
en otro archivo personalizado si se desean agregar configuraciones adicionales


## Aura

Se encuentra ubicada en la ruta:

https://10.203.222.115/

Se inicia sesión con usuario de red y contraseña

## Estructura

La estructura de este proyecto es la siguiente:

```
ruta-raiz/
├── config/
│   ├── credentials/
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   └── models.py
│   ├── settings/
│   │   ├── base.py
│   │   ├── dev.py
│   │   └── prod.py
│   ├── utils/
│   │   ├── __init__.py
│   │   └── crypto_tool.py
│   ├── __init__.py
│   ├── asgi.py
│   ├── urls.py
│   └── wsgi.py
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── manage.py
├── pyproject.toml
├── README.md
├── requirements.local.txt
└── requirements.txt
```

## Calidad

Para evaluar la calidad del codigo, ejecutar:

```
pre-commit run --all-files
```

## Fixtures

Para cargar los datos iniciales en la base de datos

```
python manage.py loaddata fixtures/permissions.json
```

Nota: Se debe precargar los datos de django_content_type

## Redis

Para correr redis de forma local se hace de esta forma

```
docker run --name redis-local -p 6379:6379 -d redis
```
