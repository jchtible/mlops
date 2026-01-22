# API de Prédiction de Churn Client

API FastAPI pour prédire le churn client en utilisant un modèle scikit-learn (Random Forest).

## Architecture

```
mlops/
├── main.py              # Application FastAPI
├── train_model.py       # Script d'entraînement du modèle
├── test_api.py          # Script de test de l'API
├── requirements.txt     # Dépendances Python
├── customer_churn.csv   # Données d'entraînement
└── model/
    └── churn_model.joblib  # Modèle entraîné
```

## Installation

### 1. Créer un environnement virtuel

```bash
python -m venv venv
```

### 2. Activer l'environnement

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

## Utilisation

### Étape 1: Entraîner le modèle

Avant de lancer l'API, vous devez entraîner le modèle:

```bash
python train_model.py
```

Cela va:
- Charger les données depuis `customer_churn.csv`
- Entraîner un modèle Random Forest
- Évaluer les performances
- Sauvegarder le modèle dans `model/churn_model.joblib`

### Étape 2: Lancer l'API

```bash
python main.py
```

L'API sera accessible sur `http://localhost:8000`

Ou avec uvicorn directement:

```bash
uvicorn main:app --reload
```

### Étape 3: Tester l'API

Dans un autre terminal:

```bash
python test_api.py
```

## Endpoints de l'API

### 1. Root - Informations générales
```http
GET /
```

### 2. Health Check
```http
GET /health
```
Vérifie que l'API fonctionne et que le modèle est chargé.

### 3. Informations du modèle
```http
GET /model/info
```
Retourne des informations sur le modèle chargé.

### 4. Prédiction unique
```http
POST /predict
```

**Body:**
```json
{
  "Age": 42.0,
  "Total_Purchase": 11066.80,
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

### 5. Prédiction en batch
```http
POST /predict/batch
```

**Body:**
```json
{
  "customers": [
    {
      "Age": 42.0,
      "Total_Purchase": 11066.80,
      "Account_Manager": 0,
      "Years": 7.22,
      "Num_Sites": 8
    },
    {
      "Age": 35.0,
      "Total_Purchase": 8500.00,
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

## Documentation Interactive

Une fois l'API lancée, accédez à la documentation interactive:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Exemples avec curl

### Prédiction unique
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d "{\"Age\": 42.0, \"Total_Purchase\": 11066.80, \"Account_Manager\": 0, \"Years\": 7.22, \"Num_Sites\": 8}"
```

### Health check
```bash
curl http://localhost:8000/health
```

## Features du modèle

Le modèle utilise les features suivantes pour la prédiction:

- **Age**: Âge du client
- **Total_Purchase**: Total des achats effectués
- **Account_Manager**: Présence d'un account manager (0 = Non, 1 = Oui)
- **Years**: Nombre d'années en tant que client
- **Num_Sites**: Nombre de sites du client

## Performances du modèle

Le modèle Random Forest est évalué sur:
- Matrice de confusion
- Rapport de classification (précision, recall, F1-score)
- Score AUC-ROC
- Importance des features

## Technologies utilisées

- **FastAPI**: Framework web moderne et rapide
- **Pydantic**: Validation des données
- **scikit-learn**: Machine learning
- **pandas**: Manipulation des données
- **uvicorn**: Serveur ASGI
- **joblib**: Sérialisation du modèle

## Développement

### Modifier le modèle

Pour changer le type de modèle ou les hyperparamètres, modifiez [train_model.py](train_model.py:42-48):

```python
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('classifier', RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    ))
])
```

### Ajouter des features

1. Modifiez `feature_columns` dans [train_model.py](train_model.py:24)
2. Mettez à jour le schéma `CustomerData` dans [main.py](main.py:36-60)
3. Réentraînez le modèle

## Déploiement

### Docker (optionnel)

Créez un `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build et run:
```bash
docker build -t churn-api .
docker run -p 8000:8000 churn-api
```

## Troubleshooting

### Le modèle n'est pas chargé
- Vérifiez que `model/churn_model.joblib` existe
- Exécutez `python train_model.py` pour créer le modèle

### Erreur lors de l'installation des dépendances
- Assurez-vous d'utiliser Python 3.8+
- Mettez à jour pip: `pip install --upgrade pip`

### L'API ne démarre pas
- Vérifiez que le port 8000 n'est pas déjà utilisé
- Changez le port: `uvicorn main:app --port 8080`

## License

MIT
