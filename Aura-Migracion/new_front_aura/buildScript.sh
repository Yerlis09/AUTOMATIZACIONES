# ---------------------------------------------------------
# --- 1° First Stage Compilation and Build Static Files ---
# ---------------------------------------------------------
yarn install
npm run build
mkdir -p dist/deploy
mkdir -p dist/deploy/ingresstransversal
cp -r dist/* dist/
cp despliegue/deploy.json dist/deploy/
cp despliegue/Dockerfile/Dockerfile dist/deploy/
cp despliegue/produccion/nginx.conf dist/deploy/
cp despliegue/produccion/deployment.yml dist/deploy/deployment-prod.yml
cp despliegue/produccion/ingress-service-transversal.yml dist/deploy/ingresstransversal/prod-ingress-service-transversal.yml
