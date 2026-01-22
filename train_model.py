"""
Script pour entraîner le modèle de prédiction de churn
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import os

def train_churn_model(data_path='customer_churn.csv', model_output_path='model/churn_model.joblib'):
    """
    Entraîne un modèle de prédiction de churn

    Args:
        data_path: Chemin vers le fichier CSV
        model_output_path: Chemin de sauvegarde du modèle
    """
    print("🚀 Début de l'entraînement du modèle...")

    # 1. Charger les données
    print(f"\n📊 Chargement des données depuis {data_path}")
    df = pd.read_csv(data_path)
    print(f"   - Nombre de lignes: {len(df)}")
    print(f"   - Nombre de colonnes: {len(df.columns)}")

    # 2. Sélectionner les features numériques pertinentes
    feature_columns = ['Age', 'Total_Purchase', 'Account_Manager', 'Years', 'Num_Sites']
    X = df[feature_columns]
    y = df['Churn']

    print(f"\n📋 Features utilisées: {feature_columns}")
    print(f"   - Distribution du churn:")
    print(f"     • Pas de churn (0): {(y == 0).sum()} ({(y == 0).sum() / len(y) * 100:.1f}%)")
    print(f"     • Churn (1): {(y == 1).sum()} ({(y == 1).sum() / len(y) * 100:.1f}%)")

    # 3. Diviser les données
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\n✂️ Données divisées:")
    print(f"   - Train: {len(X_train)} échantillons")
    print(f"   - Test: {len(X_test)} échantillons")

    # 4. Créer le pipeline avec prétraitement et modèle
    print("\n🔨 Construction du pipeline...")
    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        ))
    ])

    # 5. Entraîner le modèle
    print("🎯 Entraînement du modèle...")
    pipeline.fit(X_train, y_train)

    # 6. Évaluer le modèle
    print("\n📈 Évaluation du modèle:")
    y_pred = pipeline.predict(X_test)
    y_pred_proba = pipeline.predict_proba(X_test)[:, 1]

    print("\n   Matrice de confusion:")
    cm = confusion_matrix(y_test, y_pred)
    print(f"   {cm}")

    print("\n   Rapport de classification:")
    print(classification_report(y_test, y_pred, target_names=['No Churn', 'Churn']))

    auc_score = roc_auc_score(y_test, y_pred_proba)
    print(f"\n   AUC-ROC Score: {auc_score:.4f}")

    # 7. Feature importance
    print("\n🎯 Importance des features:")
    feature_importance = pipeline.named_steps['classifier'].feature_importances_
    for feature, importance in zip(feature_columns, feature_importance):
        print(f"   - {feature}: {importance:.4f}")

    # 8. Sauvegarder le modèle
    os.makedirs(os.path.dirname(model_output_path), exist_ok=True)

    model_data = {
        'model': pipeline,
        'features': feature_columns,
        'metrics': {
            'auc_roc': float(auc_score),
            'train_size': len(X_train),
            'test_size': len(X_test)
        }
    }

    joblib.dump(model_data, model_output_path)
    print(f"\n💾 Modèle sauvegardé dans {model_output_path}")
    print("✅ Entraînement terminé avec succès!")

    return pipeline, feature_columns


if __name__ == "__main__":
    # Vérifier si le fichier de données existe
    if not os.path.exists('customer_churn.csv'):
        print("❌ Erreur: Le fichier 'customer_churn.csv' n'existe pas!")
        print("   Veuillez placer le fichier CSV dans le répertoire courant.")
        exit(1)

    # Entraîner le modèle
    train_churn_model()
