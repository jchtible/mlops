# Tests Unitaires - Churn Prediction App

Documentation des tests unitaires pour l'application de prédiction de churn.

## Résultats des tests

✅ **4 tests passés avec succès**
📊 **Couverture de code: 88%**

## Tests implémentés

### Test 1: `test_home_page_loads`
**Objectif:** Vérifier que la page d'accueil se charge correctement

**Ce qui est testé:**
- ✓ Status HTTP 200
- ✓ Présence du titre "Churn Prediction AI"
- ✓ Présence de tous les champs du formulaire (Age, Account Manager, Ancienneté, Nombre de sites)
- ✓ Présence de la balise `<form>`

**Pourquoi c'est important:**
Ce test garantit que l'interface utilisateur est accessible et que tous les éléments nécessaires sont présents.

---

### Test 2: `test_prediction_with_valid_data`
**Objectif:** Vérifier qu'une prédiction fonctionne avec des données valides

**Ce qui est testé:**
- ✓ Soumission réussie du formulaire
- ✓ Affichage de la probabilité de churn
- ✓ Affichage du statut du client (Fidèle ou Risque)
- ✓ Retour des données soumises dans la réponse

**Données de test:**
```python
{
    'Age': 42,
    'Account_Manager': 0,
    'Years': 7.22,
    'Num_Sites': 8
}
```

**Pourquoi c'est important:**
Ce test valide le flux complet de prédiction end-to-end avec des données réalistes.

---

### Test 3: `test_prediction_with_edge_cases`
**Objectif:** Vérifier le comportement avec des cas limites

**Ce qui est testé:**
- ✓ **Cas 1:** Jeune client (18 ans, 0.5 an d'ancienneté, 1 site, sans account manager)
- ✓ **Cas 2:** Client âgé (100 ans, 15 ans d'ancienneté, 20 sites, avec account manager)
- ✓ **Cas 3:** Nouveau client (35 ans, 0.1 an d'ancienneté, 3 sites, avec account manager)

**Pourquoi c'est important:**
Ces tests garantissent que l'application gère correctement les valeurs extrêmes et ne plante pas avec des données inhabituelles.

---

### Test Bonus: `test_model_predictions_consistency`
**Objectif:** Vérifier la cohérence du modèle ML

**Ce qui est testé:**
- ✓ Le modèle est chargé correctement
- ✓ Même entrée = même sortie (déterminisme)
- ✓ Les probabilités sont valides (entre 0 et 1)
- ✓ Les probabilités somment à 1.0

**Pourquoi c'est important:**
Ce test garantit que le modèle est stable et prévisible, ce qui est crucial pour une application ML en production.

---

## Exécuter les tests

### Installation des dépendances de test

```bash
# Installer les dépendances de dev (pytest, pytest-cov)
uv sync --extra dev
```

### Exécuter tous les tests

```bash
# Exécution simple
uv run pytest test_app.py

# Avec mode verbose
uv run pytest test_app.py -v

# Avec les print statements
uv run pytest test_app.py -v -s
```

### Exécuter un test spécifique

```bash
# Test 1 uniquement
uv run pytest test_app.py::test_home_page_loads -v

# Test 2 uniquement
uv run pytest test_app.py::test_prediction_with_valid_data -v

# Test 3 uniquement
uv run pytest test_app.py::test_prediction_with_edge_cases -v
```

### Rapport de couverture

```bash
# Rapport dans le terminal
uv run pytest test_app.py --cov=app --cov-report=term-missing

# Génerer un rapport HTML
uv run pytest test_app.py --cov=app --cov-report=html

# Ouvrir le rapport HTML
start htmlcov/index.html  # Windows
open htmlcov/index.html   # Mac
xdg-open htmlcov/index.html  # Linux
```

### Tests avec marqueurs

```bash
# Tests unitaires seulement
uv run pytest -m unit

# Tests d'intégration seulement
uv run pytest -m integration

# Exclure les tests lents
uv run pytest -m "not slow"
```

## Configuration

### pytest.ini
Le fichier [pytest.ini](pytest.ini) contient la configuration des tests:
- Répertoires de test
- Options par défaut
- Marqueurs personnalisés
- Configuration de couverture

### Marqueurs disponibles

- `@pytest.mark.unit` - Tests unitaires
- `@pytest.mark.integration` - Tests d'intégration
- `@pytest.mark.slow` - Tests lents

## Couverture de code

### Résultats actuels

```
Name     Stmts   Miss  Cover   Missing
--------------------------------------
app.py      26      3    88%   46-47, 51
--------------------------------------
```

**Lignes non couvertes:**
- Ligne 46-47: Gestion d'erreur (cas exceptionnel)
- Ligne 51: Point d'entrée `if __name__ == '__main__'`

**Objectif:** Maintenir >85% de couverture

## Intégration CI/CD

### GitHub Actions

Créez `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      - name: Install UV
        run: curl -LsSf https://astral.sh/uv/install.sh | sh
      - name: Install dependencies
        run: uv sync --extra dev
      - name: Run tests
        run: uv run pytest test_app.py --cov=app --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

### Pre-commit hook

Ajoutez à `.git/hooks/pre-commit`:

```bash
#!/bin/sh
echo "Running tests before commit..."
uv run pytest test_app.py -q
if [ $? -ne 0 ]; then
    echo "Tests failed! Commit aborted."
    exit 1
fi
```

## Bonnes pratiques

### Structure des tests

Chaque test suit le pattern **AAA (Arrange-Act-Assert)**:

1. **Arrange:** Préparer les données et l'environnement
2. **Act:** Exécuter l'action à tester
3. **Assert:** Vérifier les résultats

### Exemple

```python
def test_example(client):
    # Arrange
    data = {'Age': 42, 'Years': 7}

    # Act
    response = client.post('/predict', data=data)

    # Assert
    assert response.status_code == 200
```

### Nommage

- Fonctions: `test_<what>_<condition>_<expected>`
- Fixtures: Noms descriptifs (ex: `client`, `sample_data`)
- Messages d'assertion: Clairs et explicites

### Isolation

- Chaque test est indépendant
- Utilisation de fixtures pour partager le setup
- Pas d'état partagé entre tests

## Ajouter de nouveaux tests

### Template

```python
def test_new_feature(client):
    """
    Description de ce qui est testé

    Ce test vérifie:
    - Point 1
    - Point 2
    """
    # Arrange
    test_data = {...}

    # Act
    response = client.post('/endpoint', data=test_data)

    # Assert
    assert response.status_code == 200
    assert 'expected' in response.data.decode()
```

### Tests recommandés à ajouter

1. **Test de validation des entrées**
   - Age négatif
   - Valeurs manquantes
   - Types incorrects

2. **Test de performance**
   - Temps de réponse <100ms
   - Charge simultanée

3. **Test de sécurité**
   - Injection SQL
   - XSS
   - CSRF

4. **Test d'erreur**
   - Modèle non disponible
   - Données corrompues
   - Timeout

## Débogage des tests

### Afficher les print statements

```bash
uv run pytest test_app.py -v -s
```

### Mode debug avec pdb

```python
def test_debug(client):
    import pdb; pdb.set_trace()
    response = client.get('/')
    assert response.status_code == 200
```

### Logs détaillés

```bash
uv run pytest test_app.py --log-cli-level=DEBUG
```

## Métriques de qualité

- ✅ **Couverture:** 88% (objectif: >85%)
- ✅ **Temps d'exécution:** 27s (objectif: <30s)
- ✅ **Taux de réussite:** 100% (4/4)
- ✅ **Pas de warnings critiques**

## Resources

- [Documentation pytest](https://docs.pytest.org/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
- [Testing Flask applications](https://flask.palletsprojects.com/en/latest/testing/)
- [Best practices testing](https://testdriven.io/blog/modern-tdd/)

## Support

Pour toute question ou problème avec les tests:
1. Vérifiez que les dépendances sont installées: `uv sync --extra dev`
2. Vérifiez que le modèle existe: `ls data/churn_model_clean.pkl`
3. Exécutez les tests en mode verbose: `pytest test_app.py -vv`

## License

MIT
