from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import numpy as np
import pandas as pd
from typing import List, Optional
import os

app = FastAPI(
    title="Customer Churn Prediction API",
    description="API pour prédire le churn client avec un modèle sklearn",
    version="1.0.0"
)

# Chemin du modèle
MODEL_PATH = "model/churn_model.joblib"

# Charger le modèle au démarrage
model = None
feature_names = None

@app.on_event("startup")
async def load_model():
    """Charge le modèle au démarrage de l'application"""
    global model, feature_names
    if os.path.exists(MODEL_PATH):
        model_data = joblib.load(MODEL_PATH)
        model = model_data['model']
        feature_names = model_data['features']
        print(f"✓ Modèle chargé avec succès depuis {MODEL_PATH}")
    else:
        print(f"⚠ Aucun modèle trouvé. Veuillez entraîner un modèle d'abord.")


# Schémas Pydantic
class CustomerData(BaseModel):
    """Données d'un client pour la prédiction"""
    Age: float = Field(..., description="Âge du client", ge=18, le=100)
    Total_Purchase: float = Field(..., description="Total des achats", ge=0)
    Account_Manager: int = Field(..., description="A un account manager (0/1)", ge=0, le=1)
    Years: float = Field(..., description="Nombre d'années client", ge=0)
    Num_Sites: int = Field(..., description="Nombre de sites", ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "Age": 42.0,
                "Total_Purchase": 11066.80,
                "Account_Manager": 0,
                "Years": 7.22,
                "Num_Sites": 8
            }
        }


class BatchPredictionRequest(BaseModel):
    """Requête pour prédictions en batch"""
    customers: List[CustomerData]


class PredictionResponse(BaseModel):
    """Réponse de prédiction"""
    churn_prediction: int = Field(..., description="Prédiction (0=Non, 1=Oui)")
    churn_probability: float = Field(..., description="Probabilité de churn")

    class Config:
        json_schema_extra = {
            "example": {
                "churn_prediction": 1,
                "churn_probability": 0.85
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
    features: Optional[List[str]]


# Routes
@app.get("/")
async def root():
    """Point d'entrée de l'API"""
    return {
        "message": "API de prédiction de churn client",
        "endpoints": {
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
        "model_loaded": model is not None
    }


@app.get("/model/info", response_model=ModelInfo)
async def get_model_info():
    """Retourne les informations sur le modèle chargé"""
    if model is None:
        return ModelInfo(
            model_loaded=False,
            model_type=None,
            features=None
        )

    return ModelInfo(
        model_loaded=True,
        model_type=type(model).__name__,
        features=feature_names
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict_churn(customer: CustomerData):
    """
    Prédit le churn pour un client unique

    - **Age**: Âge du client
    - **Total_Purchase**: Total des achats
    - **Account_Manager**: A un account manager (0 ou 1)
    - **Years**: Nombre d'années en tant que client
    - **Num_Sites**: Nombre de sites
    """
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non disponible. Veuillez entraîner un modèle d'abord."
        )

    try:
        # Préparer les données
        features_dict = customer.model_dump()
        features_df = pd.DataFrame([features_dict], columns=feature_names)

        # Prédiction
        prediction = model.predict(features_df)[0]
        probability = model.predict_proba(features_df)[0][1]

        return PredictionResponse(
            churn_prediction=int(prediction),
            churn_probability=float(probability)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la prédiction: {str(e)}")


@app.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest):
    """
    Prédit le churn pour plusieurs clients en une seule requête
    """
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non disponible. Veuillez entraîner un modèle d'abord."
        )

    try:
        # Préparer les données
        customers_data = [customer.model_dump() for customer in request.customers]
        features_df = pd.DataFrame(customers_data, columns=feature_names)

        # Prédictions
        predictions = model.predict(features_df)
        probabilities = model.predict_proba(features_df)[:, 1]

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
        raise HTTPException(status_code=500, detail=f"Erreur lors de la prédiction: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
