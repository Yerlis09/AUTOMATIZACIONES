# -------------------------------------------
# --- 2° Second Stage NGINX Configuration ---
# -------------------------------------------
FROM nginx:1.17.1-alpine

# Configurar la zona horaria mediante una variable de entorno
ENV TZ=America/Bogota
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Copiar el contenido de la aplicación al directorio de NGINX
COPY aura-front-end /usr/share/nginx/html

# Copiar el archivo de configuración de NGINX
COPY aura-front-end/deploy/nginx.conf /etc/nginx/nginx.conf

# Exponer el puerto 8080
EXPOSE 8080

# Ejecutar NGINX en primer plano
CMD ["nginx", "-g", "daemon off;"]
