"""
Script pour tester l'API de prédiction de churn
"""
import httpx
import json

# URL de base de l'API
BASE_URL = "http://localhost:8000"


def test_health():
    """Teste l'endpoint de health check"""
    print("🏥 Test de l'endpoint /health")
    response = httpx.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}\n")


def test_model_info():
    """Teste l'endpoint d'information du modèle"""
    print("ℹ️  Test de l'endpoint /model/info")
    response = httpx.get(f"{BASE_URL}/model/info")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}\n")


def test_single_prediction():
    """Teste une prédiction unique"""
    print("🔮 Test de prédiction unique /predict")

    customer_data = {
        "Age": 42.0,
        "Total_Purchase": 11066.80,
        "Account_Manager": 0,
        "Years": 7.22,
        "Num_Sites": 8
    }

    print(f"   Données client: {json.dumps(customer_data, indent=2)}")

    response = httpx.post(
        f"{BASE_URL}/predict",
        json=customer_data,
        timeout=30.0
    )

    print(f"   Status: {response.status_code}")
    result = response.json()
    print(f"   Prédiction: {result['churn_prediction']} ({'Churn' if result['churn_prediction'] == 1 else 'Pas de churn'})")
    print(f"   Probabilité: {result['churn_probability']:.2%}\n")


def test_batch_prediction():
    """Teste une prédiction en batch"""
    print("📦 Test de prédiction en batch /predict/batch")

    batch_data = {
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
            },
            {
                "Age": 50.0,
                "Total_Purchase": 15000.00,
                "Account_Manager": 1,
                "Years": 8.0,
                "Num_Sites": 12
            }
        ]
    }

    print(f"   Nombre de clients: {len(batch_data['customers'])}")

    response = httpx.post(
        f"{BASE_URL}/predict/batch",
        json=batch_data,
        timeout=30.0
    )

    print(f"   Status: {response.status_code}")
    result = response.json()
    print(f"   Nombre de prédictions: {result['count']}\n")

    for i, pred in enumerate(result['predictions'], 1):
        print(f"   Client {i}:")
        print(f"      - Prédiction: {pred['churn_prediction']} ({'Churn' if pred['churn_prediction'] == 1 else 'Pas de churn'})")
        print(f"      - Probabilité: {pred['churn_probability']:.2%}")


def main():
    """Exécute tous les tests"""
    print("=" * 60)
    print("🧪 Tests de l'API de prédiction de churn")
    print("=" * 60 + "\n")

    try:
        test_health()
        test_model_info()
        test_single_prediction()
        test_batch_prediction()

        print("=" * 60)
        print("✅ Tous les tests sont terminés!")
        print("=" * 60)

    except httpx.ConnectError:
        print("❌ Erreur: Impossible de se connecter à l'API")
        print("   Assurez-vous que l'API est lancée avec: python main.py")
    except Exception as e:
        print(f"❌ Erreur lors des tests: {e}")


if __name__ == "__main__":
    main()
