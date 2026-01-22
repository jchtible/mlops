"""
API FastAPI pour la prédiction de churn client
Compatible avec le modèle entraîné par train.py
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import numpy as np
from typing import List, Optional
import os

app = FastAPI(
    title="Customer Churn Prediction API",
    description="API pour prédire le churn client avec un modèle de régression logistique",
    version="1.0.0"
)

# Chemin du modèle
MODEL_PATH = "data/churn_model_clean.pkl"

# Variables globales pour le modèle
model = None
feature_names = ['Age', 'Account_Manager', 'Years', 'Num_Sites']


@app.on_event("startup")
async def load_model():
    """Charge le modèle au démarrage de l'application"""
    global model
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print(f"[OK] Modele charge avec succes depuis {MODEL_PATH}")
    else:
        print(f"[WARN] Aucun modele trouve a {MODEL_PATH}")
        print("   Veuillez d'abord executer: uv run train.py")


# Schémas Pydantic
class CustomerData(BaseModel):
    """Données d'un client pour la prédiction"""
    Age: float = Field(..., description="Age du client", ge=18, le=100)
    Account_Manager: int = Field(..., description="A un account manager (0/1)", ge=0, le=1)
    Years: float = Field(..., description="Nombre d'annees client", ge=0)
    Num_Sites: int = Field(..., description="Nombre de sites", ge=0)

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "Age": 42.0,
                "Account_Manager": 0,
                "Years": 7.22,
                "Num_Sites": 8
            }]
        }
    }


class BatchPredictionRequest(BaseModel):
    """Requête pour prédictions en batch"""
    customers: List[CustomerData]


class PredictionResponse(BaseModel):
    """Réponse de prédiction"""
    churn_prediction: int = Field(..., description="Prediction (0=Non, 1=Oui)")
    churn_probability: float = Field(..., description="Probabilite de churn")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "churn_prediction": 1,
                "churn_probability": 0.85
            }]
        }
    }


class BatchPredictionResponse(BaseModel):
    """Réponse pour prédictions en batch"""
    predictions: List[PredictionResponse]
    count: int


class ModelInfo(BaseModel):
    """Informations sur le modèle"""
    model_loaded: bool
    model_type: Optional[str]
    features: List[str]


# Routes
@app.get("/")
async def root():
    """Point d'entrée de l'API"""
    return {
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


@app.get("/health")
async def health_check():
    """Vérifie l'état de l'API et du modèle"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "model_path": MODEL_PATH
    }


@app.get("/model/info", response_model=ModelInfo)
async def get_model_info():
    """Retourne les informations sur le modèle chargé"""
    if model is None:
        raise HTTPException(
            status_code=503,
            detail=f"Modele non disponible. Executez d'abord: uv run train.py"
        )

    return ModelInfo(
        model_loaded=True,
        model_type=type(model).__name__,
        features=feature_names
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict_churn(customer: CustomerData):
    """
    Predit le churn pour un client unique

    - **Age**: Age du client
    - **Account_Manager**: A un account manager (0 ou 1)
    - **Years**: Nombre d'annees en tant que client
    - **Num_Sites**: Nombre de sites
    """
    if model is None:
        raise HTTPException(
            status_code=503,
            detail=f"Modele non disponible. Executez d'abord: uv run train.py"
        )

    try:
        # Préparer les données dans le bon ordre
        features = np.array([[
            customer.Age,
            customer.Account_Manager,
            customer.Years,
            customer.Num_Sites
        ]])

        # Prédiction
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0][1]

        return PredictionResponse(
            churn_prediction=int(prediction),
            churn_probability=float(probability)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la prédiction: {str(e)}"
        )


@app.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest):
    """
    Predit le churn pour plusieurs clients en une seule requete
    """
    if model is None:
        raise HTTPException(
            status_code=503,
            detail=f"Modele non disponible. Executez d'abord: uv run train.py"
        )

    try:
        # Préparer les données
        features = np.array([
            [c.Age, c.Account_Manager, c.Years, c.Num_Sites]
            for c in request.customers
        ])

        # Prédictions
        predictions = model.predict(features)
        probabilities = model.predict_proba(features)[:, 1]

        results = [
            PredictionResponse(
                churn_prediction=int(pred),
                churn_probability=float(prob)
            )
            for pred, prob in zip(predictions, probabilities)
        ]

        return BatchPredictionResponse(
            predictions=results,
            count=len(results)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la prédiction: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
