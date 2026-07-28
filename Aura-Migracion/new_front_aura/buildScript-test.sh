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
cp despliegue/desarrollo/nginx.conf dist/deploy/
cp despliegue/desarrollo/deployment.yml dist/deploy/
cp despliegue/desarrollo/ingress-service-transversal.yml dist/deploy/ingresstransversal/ingress-service-transversal.yml

# SonarQube
echo "sonar.exclusions=src/" >> sonar-project.properties
