# Docker Deployment Guide - Churn Prediction App

Guide complet pour deployer l'application de prediction de churn avec Docker.

## Architecture du Dockerfile Multi-Stage

Le Dockerfile utilise une approche multi-stage pour optimiser la taille de l'image finale:

### Stage 1: Builder
- Base: `python:3.13-slim`
- Installe UV (gestionnaire de packages ultra-rapide)
- Installe toutes les dependances dans un environnement virtuel
- Resultat: environnement complet mais volumineux

### Stage 2: Runtime
- Base: `python:3.13-slim`
- Copie uniquement l'environnement virtuel du stage builder
- Copie les fichiers de l'application
- Cree un utilisateur non-root pour la securite
- Resultat: image finale legere et securisee

## Prerequis

- Docker Desktop installe (Windows/Mac) ou Docker Engine (Linux)
- Le modele entraine (`data/churn_model_clean.pkl`)

## Construction de l'image

### Option 1: Avec Docker directement

```bash
# Construire l'image
docker build -t churn-prediction-app:latest .

# Verifier que l'image est creee
docker images | grep churn-prediction
```

### Option 2: Avec Docker Compose (recommande)

```bash
# Construire et demarrer
docker-compose up --build

# Demarrer en arriere-plan
docker-compose up -d --build
```

## Execution du conteneur

### Avec Docker

```bash
# Demarrer le conteneur
docker run -d \
  --name churn-app \
  -p 5000:5000 \
  --restart unless-stopped \
  churn-prediction-app:latest

# Voir les logs
docker logs -f churn-app

# Arreter le conteneur
docker stop churn-app

# Supprimer le conteneur
docker rm churn-app
```

### Avec Docker Compose

```bash
# Demarrer l'application
docker-compose up -d

# Voir les logs
docker-compose logs -f

# Arreter l'application
docker-compose down

# Arreter et supprimer les volumes
docker-compose down -v
```

## Acces a l'application

Une fois le conteneur demarre, accedez a l'application:

- **Interface web**: http://localhost:5000
- **Health check**: http://localhost:5000/ (retourne la page d'accueil)

## Verification du conteneur

```bash
# Verifier que le conteneur tourne
docker ps

# Verifier le health check
docker inspect --format='{{.State.Health.Status}}' churn-app

# Acceder au shell du conteneur (debug)
docker exec -it churn-app /bin/bash

# Voir les ressources utilisees
docker stats churn-app
```

## Optimisations de l'image

### Taille de l'image

```bash
# Voir la taille de l'image
docker images churn-prediction-app:latest

# Analyser les couches de l'image
docker history churn-prediction-app:latest
```

L'image multi-stage devrait etre significativement plus petite qu'une image single-stage.

### Securite

L'image inclut plusieurs bonnes pratiques de securite:
- ✅ Utilisateur non-root (appuser)
- ✅ Image de base minimale (slim)
- ✅ Pas de fichiers inutiles (.dockerignore)
- ✅ Health check integre
- ✅ Variables d'environnement propres

## Variables d'environnement

Vous pouvez personnaliser le comportement avec des variables d'environnement:

```bash
docker run -d \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  -e PYTHONUNBUFFERED=1 \
  churn-prediction-app:latest
```

Ou dans `docker-compose.yml`:

```yaml
environment:
  - FLASK_ENV=production
  - PYTHONUNBUFFERED=1
```

## Persistence des donnees

Si vous souhaitez monter des donnees externes:

```bash
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  churn-prediction-app:latest
```

Ou dans `docker-compose.yml`:

```yaml
volumes:
  - ./data:/app/data:ro  # read-only pour la securite
```

## Troubleshooting

### Le conteneur ne demarre pas

```bash
# Voir les logs complets
docker logs churn-app

# Verifier la configuration
docker inspect churn-app
```

### L'application n'est pas accessible

```bash
# Verifier que le port est bien mappe
docker port churn-app

# Tester depuis le conteneur
docker exec churn-app curl http://localhost:5000
```

### Probleme de modele manquant

```bash
# Verifier que le modele est dans l'image
docker exec churn-app ls -la data/

# Reconstruire l'image
docker-compose build --no-cache
```

### Memoire insuffisante

```bash
# Limiter la memoire utilisee
docker run -d \
  -p 5000:5000 \
  --memory="512m" \
  --memory-swap="1g" \
  churn-prediction-app:latest
```

## Production Deployment

Pour un deploiement en production, considerez:

### 1. Utiliser Gunicorn (plus performant que Flask dev server)

Ajoutez Gunicorn aux dependances:

```bash
uv add gunicorn
```

Modifiez le CMD dans le Dockerfile:

```dockerfile
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

### 2. Reverse Proxy avec Nginx

Creez un `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  app:
    build: .
    expose:
      - "5000"

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - app
```

### 3. Registry et Deploiement

```bash
# Tag l'image
docker tag churn-prediction-app:latest your-registry.com/churn-app:v1.0

# Push vers le registry
docker push your-registry.com/churn-app:v1.0

# Deploy sur un serveur
ssh user@server 'docker pull your-registry.com/churn-app:v1.0 && docker-compose up -d'
```

## Nettoyage

```bash
# Arreter et supprimer tous les conteneurs
docker-compose down

# Supprimer l'image
docker rmi churn-prediction-app:latest

# Nettoyer les images orphelines
docker image prune -a

# Nettoyer tout (attention!)
docker system prune -a --volumes
```

## Commandes utiles

```bash
# Reconstruire sans cache
docker-compose build --no-cache

# Voir les logs en temps reel
docker-compose logs -f --tail=100

# Redemarrer uniquement l'app
docker-compose restart churn-prediction-app

# Executer une commande dans le conteneur
docker-compose exec churn-prediction-app python -c "import joblib; print('OK')"

# Mettre a jour l'image
docker-compose pull
docker-compose up -d
```

## Performance

### Temps de build typiques
- Premier build: ~2-3 minutes
- Builds subsequents (avec cache): ~10-30 secondes

### Taille de l'image
- Image multi-stage: ~200-300 MB
- Image single-stage: ~500-800 MB
- Economie: ~60-70%

### Consommation ressources
- RAM: ~100-150 MB au repos
- CPU: <1% au repos, ~5-10% en charge

## Kubernetes (optionnel)

Pour deployer sur Kubernetes, creez un fichier `k8s-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: churn-prediction
spec:
  replicas: 3
  selector:
    matchLabels:
      app: churn-prediction
  template:
    metadata:
      labels:
        app: churn-prediction
    spec:
      containers:
      - name: app
        image: churn-prediction-app:latest
        ports:
        - containerPort: 5000
        resources:
          limits:
            memory: "512Mi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: churn-prediction-service
spec:
  selector:
    app: churn-prediction
  ports:
    - protocol: TCP
      port: 80
      targetPort: 5000
  type: LoadBalancer
```

Deployer:

```bash
kubectl apply -f k8s-deployment.yaml
kubectl get pods
kubectl get services
```

## Support

Pour plus d'informations:
- Docker documentation: https://docs.docker.com/
- Docker Compose: https://docs.docker.com/compose/
- UV documentation: https://docs.astral.sh/uv/

## License

MIT
