## Contenedores
Crear imagen

```
docker build -t micro-bff-aura .
```

Lanzar contenedor
```
docker run --name bff-container -p 8080:8080 micro-bff-aura
```

Lanzar contenedor con redis

```
docker run --name bff-container -e REDIS_HOST=host.docker.internal -p 8080:8080 micro-bff-aura
```

Parar y eliminar contenedor

```
docker stop nombre_del_contenedor
docker rm nombre_del_contenedor
```
