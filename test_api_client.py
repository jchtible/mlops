"""
Script pour tester l'API de prédiction de churn
Usage: uv run --extra dev test_api_client.py
"""
import httpx
import json
import sys

# URL de base de l'API
BASE_URL = "http://localhost:8000"


def test_health():
    """Teste l'endpoint de health check"""
    print("🏥 Test de l'endpoint /health")
    try:
        response = httpx.get(f"{BASE_URL}/health", timeout=5.0)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}\n")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Erreur: {e}\n")
        return False


def test_model_info():
    """Teste l'endpoint d'information du modèle"""
    print("ℹ️  Test de l'endpoint /model/info")
    try:
        response = httpx.get(f"{BASE_URL}/model/info", timeout=5.0)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            info = response.json()
            print(f"   Modèle chargé: {info['model_loaded']}")
            print(f"   Type de modèle: {info['model_type']}")
            print(f"   Features: {info['features']}\n")
        else:
            print(f"   Response: {response.json()}\n")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Erreur: {e}\n")
        return False


def test_single_prediction():
    """Teste une prédiction unique"""
    print("🔮 Test de prédiction unique /predict")

    customer_data = {
        "Age": 42.0,
        "Account_Manager": 0,
        "Years": 7.22,
        "Num_Sites": 8
    }

    print(f"   Données client:")
    for key, value in customer_data.items():
        print(f"      - {key}: {value}")

    try:
        response = httpx.post(
            f"{BASE_URL}/predict",
            json=customer_data,
            timeout=30.0
        )

        print(f"\n   Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            churn_label = "Churn ⚠️" if result['churn_prediction'] == 1 else "Pas de churn ✓"
            print(f"   Prédiction: {result['churn_prediction']} ({churn_label})")
            print(f"   Probabilité: {result['churn_probability']:.2%}\n")
        else:
            print(f"   Response: {response.json()}\n")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Erreur: {e}\n")
        return False


def test_batch_prediction():
    """Teste une prédiction en batch"""
    print("📦 Test de prédiction en batch /predict/batch")

    batch_data = {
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
            },
            {
                "Age": 50.0,
                "Account_Manager": 1,
                "Years": 8.0,
                "Num_Sites": 12
            }
        ]
    }

    print(f"   Nombre de clients: {len(batch_data['customers'])}")

    try:
        response = httpx.post(
            f"{BASE_URL}/predict/batch",
            json=batch_data,
            timeout=30.0
        )

        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Nombre de prédictions: {result['count']}\n")

            for i, pred in enumerate(result['predictions'], 1):
                churn_label = "Churn ⚠️" if pred['churn_prediction'] == 1 else "Pas de churn ✓"
                print(f"   Client {i}:")
                print(f"      - Prédiction: {pred['churn_prediction']} ({churn_label})")
                print(f"      - Probabilité: {pred['churn_probability']:.2%}")
        else:
            print(f"   Response: {response.json()}\n")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Erreur: {e}\n")
        return False


def main():
    """Exécute tous les tests"""
    print("=" * 60)
    print("🧪 Tests de l'API de prédiction de churn")
    print("=" * 60 + "\n")

    results = []

    try:
        results.append(("Health Check", test_health()))
        results.append(("Model Info", test_model_info()))
        results.append(("Single Prediction", test_single_prediction()))
        results.append(("Batch Prediction", test_batch_prediction()))

        print("=" * 60)
        print("📊 Résultats des tests:")
        print("=" * 60)

        for test_name, success in results:
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"{status} - {test_name}")

        all_passed = all(result[1] for result in results)

        print("=" * 60)
        if all_passed:
            print("✅ Tous les tests ont réussi!")
        else:
            print("⚠️  Certains tests ont échoué")
        print("=" * 60)

        return 0 if all_passed else 1

    except httpx.ConnectError:
        print("\n❌ Erreur: Impossible de se connecter à l'API")
        print("   Assurez-vous que l'API est lancée avec: uv run api.py")
        return 1
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
