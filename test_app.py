"""
Tests unitaires pour l'application Flask de prediction de churn
Execution: pytest test_app.py -v
"""
import pytest
import sys
import os

# Ajouter le repertoire courant au path pour importer app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app


@pytest.fixture
def client():
    """
    Fixture pytest pour creer un client de test Flask
    """
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_home_page_loads(client):
    """
    Test 1: Verifie que la page d'accueil se charge correctement

    Ce test verifie:
    - Le status code est 200 (OK)
    - Le contenu HTML contient le titre de l'application
    - Les elements du formulaire sont presents
    """
    response = client.get('/')

    # Verifier le status code
    assert response.status_code == 200, "La page d'accueil devrait retourner un status 200"

    # Verifier le contenu HTML
    html = response.data.decode('utf-8')
    assert 'Churn Prediction AI' in html, "Le titre devrait etre present"
    assert 'Age du client' in html, "Le formulaire devrait contenir le champ Age"
    assert 'Account Manager' in html, "Le formulaire devrait contenir le champ Account Manager"
    assert 'Anciennete' in html, "Le formulaire devrait contenir le champ Anciennete"
    assert 'Nombre de sites' in html, "Le formulaire devrait contenir le champ Nombre de sites"
    assert '<form' in html, "La page devrait contenir un formulaire"

    print("✓ Test 1 reussi: Page d'accueil chargee correctement")


def test_prediction_with_valid_data(client):
    """
    Test 2: Verifie qu'une prediction fonctionne avec des donnees valides

    Ce test verifie:
    - Le formulaire accepte des donnees valides
    - Une prediction est retournee
    - Le resultat contient une probabilite
    - Le format de la reponse est correct
    """
    # Donnees de test valides
    form_data = {
        'Age': 42,
        'Account_Manager': 0,
        'Years': 7.22,
        'Num_Sites': 8
    }

    # Envoyer la requete POST
    response = client.post('/predict', data=form_data, follow_redirects=True)

    # Verifier le status code
    assert response.status_code == 200, "La prediction devrait retourner un status 200"

    # Verifier le contenu de la reponse
    html = response.data.decode('utf-8')
    assert 'Probabilite de churn' in html, "Le resultat devrait afficher la probabilite"
    assert ('Client Fidele' in html or 'Risque de Churn' in html), \
        "Le resultat devrait indiquer le statut du client"

    # Verifier que les donnees soumises sont affichees
    assert '42' in html, "L'age soumis devrait etre affiche"
    assert '7.22' in html or '7,22' in html, "L'anciennete soumise devrait etre affichee"
    assert '8' in html, "Le nombre de sites devrait etre affiche"

    print("✓ Test 2 reussi: Prediction effectuee avec succes")


def test_prediction_with_edge_cases(client):
    """
    Test 3: Verifie le comportement avec des cas limites

    Ce test verifie:
    - Age minimum (18 ans)
    - Age maximum (100 ans)
    - Anciennete de 0 an
    - Client avec account manager
    - Nombre de sites eleve
    """
    # Test cas 1: Jeune client sans experience
    form_data_young = {
        'Age': 18,
        'Account_Manager': 0,
        'Years': 0.5,
        'Num_Sites': 1
    }

    response = client.post('/predict', data=form_data_young, follow_redirects=True)
    assert response.status_code == 200, "Devrait accepter un jeune client"
    html = response.data.decode('utf-8')
    assert 'Probabilite de churn' in html, "Devrait retourner une prediction"

    # Test cas 2: Client age avec experience
    form_data_senior = {
        'Age': 100,
        'Account_Manager': 1,
        'Years': 15.0,
        'Num_Sites': 20
    }

    response = client.post('/predict', data=form_data_senior, follow_redirects=True)
    assert response.status_code == 200, "Devrait accepter un client age"
    html = response.data.decode('utf-8')
    assert 'Probabilite de churn' in html, "Devrait retourner une prediction"

    # Test cas 3: Nouveau client
    form_data_new = {
        'Age': 35,
        'Account_Manager': 1,
        'Years': 0.1,
        'Num_Sites': 3
    }

    response = client.post('/predict', data=form_data_new, follow_redirects=True)
    assert response.status_code == 200, "Devrait accepter un nouveau client"
    html = response.data.decode('utf-8')
    assert 'Probabilite de churn' in html, "Devrait retourner une prediction"
    assert 'Account Manager' in html and 'Oui' in html, \
        "Devrait afficher que le client a un account manager"

    print("✓ Test 3 reussi: Cas limites geres correctement")


def test_model_predictions_consistency():
    """
    Test bonus: Verifie la coherence des predictions du modele

    Ce test verifie que le modele charge correctement et fait des predictions
    coherentes (memes entrees = memes sorties)
    """
    from app import model
    import numpy as np

    # Verifier que le modele est charge
    assert model is not None, "Le modele devrait etre charge"

    # Test de coherence: memes donnees = meme prediction
    features = np.array([[42, 0, 7.22, 8]])

    prediction1 = model.predict(features)[0]
    prediction2 = model.predict(features)[0]

    assert prediction1 == prediction2, \
        "Le modele devrait retourner la meme prediction pour les memes donnees"

    # Verifier que predict_proba retourne des probabilites valides
    proba = model.predict_proba(features)[0]
    assert len(proba) == 2, "Devrait retourner 2 probabilites (no churn, churn)"
    assert 0 <= proba[0] <= 1, "Probabilite devrait etre entre 0 et 1"
    assert 0 <= proba[1] <= 1, "Probabilite devrait etre entre 0 et 1"
    assert abs(proba[0] + proba[1] - 1.0) < 0.0001, \
        "Les probabilites devraient sommer a 1"

    print("✓ Test bonus reussi: Modele coherent et fonctionnel")


if __name__ == '__main__':
    # Permettre d'executer les tests directement avec python
    pytest.main([__file__, '-v', '--tb=short'])
