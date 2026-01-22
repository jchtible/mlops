# API de Prédiction de Churn Client avec UV

API FastAPI pour prédire le churn client en utilisant un modèle de régression logistique sklearn.

## Structure du projet

```
mlops/
├── api.py                    # Application FastAPI
├── train.py                  # Script d'entraînement du modèle
├── test_api_client.py        # Tests de l'API
├── pyproject.toml            # Configuration du projet UV
├── uv.lock                   # Fichier de verrouillage UV
├── data/
│   ├── train_data.csv        # Données d'entraînement
│   └── churn_model_clean.pkl # Modèle entraîné
└── .venv/                    # Environnement virtuel
```

## Installation avec UV

### 1. Installer UV (si pas déjà fait)

```bash
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Linux/Mac
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Installer les dépendances

```bash
# Installer les dépendances du projet
uv sync

# Installer également les dépendances de développement (pour les tests)
uv sync --extra dev
```

## Utilisation

### Étape 1: Entraîner le modèle

Le modèle doit être entraîné avant de lancer l'API:

```bash
uv run train.py
```

Cela va:
- Charger les données depuis `data/train_data.csv`
- Entraîner un modèle de régression logistique
- Sauvegarder le modèle dans `data/churn_model_clean.pkl`

### Étape 2: Lancer l'API

```bash
uv run api.py
```

L'API sera accessible sur `http://localhost:8000`

Ou avec uvicorn directement:

```bash
uv run uvicorn api:app --reload
```

Options utiles:
- `--reload`: Recharge automatiquement l'API lors de modifications du code
- `--port 8080`: Change le port (par défaut 8000)
- `--host 0.0.0.0`: Rend l'API accessible depuis d'autres machines

### Étape 3: Tester l'API

Dans un autre terminal:

```bash
uv run --extra dev test_api_client.py
```

## Documentation de l'API

### Documentation interactive

Une fois l'API lancée, accédez à:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Endpoints disponibles

#### 1. Root - Informations générales
```http
GET /
```

**Response:**
```json
{
  "message": "API de prédiction de churn client",
  "version": "1.0.0",
  "model": "Logistic Regression",
  "endpoints": {
    "docs": "/docs",
    "health": "/health",
    "predict": "/predict (POST)",
    "predict_batch": "/predict/batch (POST)",
    "model_info": "/model/info"
  }
}
```

#### 2. Health Check
```http
GET /health
```

Vérifie que l'API fonctionne et que le modèle est chargé.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "data/churn_model_clean.pkl"
}
```

#### 3. Informations du modèle
```http
GET /model/info
```

Retourne des informations sur le modèle chargé.

**Response:**
```json
{
  "model_loaded": true,
  "model_type": "LogisticRegression",
  "features": ["Age", "Account_Manager", "Years", "Num_Sites"]
}
```

#### 4. Prédiction unique
```http
POST /predict
```

Prédit le churn pour un client.

**Request Body:**
```json
{
  "Age": 42.0,
  "Account_Manager": 0,
  "Years": 7.22,
  "Num_Sites": 8
}
```

**Response:**
```json
{
  "churn_prediction": 1,
  "churn_probability": 0.85
}
```

**Détails des champs:**
- `Age`: Âge du client (18-100)
- `Account_Manager`: A un account manager (0=Non, 1=Oui)
- `Years`: Nombre d'années en tant que client (≥0)
- `Num_Sites`: Nombre de sites (≥0)

**Réponse:**
- `churn_prediction`: 0 (pas de churn) ou 1 (churn)
- `churn_probability`: Probabilité de churn (0.0-1.0)

#### 5. Prédiction en batch
```http
POST /predict/batch
```

Prédit le churn pour plusieurs clients en une seule requête.

**Request Body:**
```json
{
  "customers": [
    {
      "Age": 42.0,
      "Account_Manager": 0,
      "Years": 7.22,
      "Num_Sites": 8
    },
    {
      "Age": 35.0,
      "Account_Manager": 1,
      "Years": 4.5,
      "Num_Sites": 6
    }
  ]
}
```

**Response:**
```json
{
  "predictions": [
    {
      "churn_prediction": 1,
      "churn_probability": 0.85
    },
    {
      "churn_prediction": 0,
      "churn_probability": 0.23
    }
  ],
  "count": 2
}
```

## Exemples avec curl

### Prédiction unique
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d "{\"Age\": 42.0, \"Account_Manager\": 0, \"Years\": 7.22, \"Num_Sites\": 8}"
```

### Prédiction en batch
```bash
curl -X POST "http://localhost:8000/predict/batch" \
  -H "Content-Type: application/json" \
  -d "{\"customers\": [{\"Age\": 42.0, \"Account_Manager\": 0, \"Years\": 7.22, \"Num_Sites\": 8}]}"
```

### Health check
```bash
curl http://localhost:8000/health
```

## Exemples avec Python

```python
import httpx

# Client HTTP
client = httpx.Client(base_url="http://localhost:8000")

# Prédiction unique
response = client.post("/predict", json={
    "Age": 42.0,
    "Account_Manager": 0,
    "Years": 7.22,
    "Num_Sites": 8
})
result = response.json()
print(f"Prédiction: {result['churn_prediction']}")
print(f"Probabilité: {result['churn_probability']:.2%}")

# Prédiction en batch
response = client.post("/predict/batch", json={
    "customers": [
        {"Age": 42.0, "Account_Manager": 0, "Years": 7.22, "Num_Sites": 8},
        {"Age": 35.0, "Account_Manager": 1, "Years": 4.5, "Num_Sites": 6}
    ]
})
results = response.json()
for i, pred in enumerate(results['predictions'], 1):
    print(f"Client {i}: {pred['churn_prediction']} ({pred['churn_probability']:.2%})")
```

## Features du modèle

Le modèle utilise 4 features pour la prédiction:

| Feature | Description | Type |
|---------|-------------|------|
| Age | Âge du client | float (18-100) |
| Account_Manager | Présence d'un account manager | int (0 ou 1) |
| Years | Nombre d'années en tant que client | float (≥0) |
| Num_Sites | Nombre de sites du client | int (≥0) |

## Développement

### Ajouter une dépendance

```bash
uv add nom-du-package
```

### Exécuter du code Python

```bash
uv run python script.py
```

### Mettre à jour les dépendances

```bash
uv sync --upgrade
```

### Structure du code

L'API est structurée avec:
- **Pydantic models** pour la validation des données
- **FastAPI routes** pour les endpoints
- **Error handling** pour les erreurs gracieuses
- **Type hints** partout pour la maintenabilité

## Troubleshooting

### Le modèle n'est pas chargé

**Erreur:** `Modèle non disponible`

**Solution:**
```bash
uv run train.py
```

### Port déjà utilisé

**Erreur:** `Address already in use`

**Solution:** Changez le port
```bash
uv run uvicorn api:app --port 8080
```

### Erreur lors de l'installation des dépendances

**Solution:** Supprimez le cache et réessayez
```bash
uv cache clean
uv sync
```

### L'API ne se connecte pas

Vérifiez que l'API est bien lancée:
```bash
curl http://localhost:8000/health
```

## Déploiement

### Docker

Créez un `Dockerfile`:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Installer UV
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copier les fichiers du projet
COPY pyproject.toml uv.lock ./
COPY data ./data
COPY api.py ./

# Installer les dépendances
RUN uv sync --frozen

# Exposer le port
EXPOSE 8000

# Lancer l'API
CMD ["uv", "run", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build et run:
```bash
docker build -t churn-api .
docker run -p 8000:8000 churn-api
```

## Commandes utiles UV

```bash
# Créer un nouveau projet
uv init

# Ajouter une dépendance
uv add fastapi

# Ajouter une dépendance de développement
uv add --dev pytest

# Supprimer une dépendance
uv remove package-name

# Exécuter un script
uv run script.py

# Synchroniser l'environnement
uv sync

# Nettoyer le cache
uv cache clean

# Afficher les dépendances
uv tree
```

## Technologies utilisées

- **FastAPI**: Framework web moderne et rapide
- **Pydantic**: Validation des données et sérialisation
- **scikit-learn**: Machine learning (Logistic Regression)
- **joblib**: Sérialisation du modèle
- **pandas**: Manipulation des données
- **numpy**: Calculs numériques
- **uvicorn**: Serveur ASGI
- **UV**: Gestionnaire de packages et d'environnements Python ultra-rapide

## License

MIT
