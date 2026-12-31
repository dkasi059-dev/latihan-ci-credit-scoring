import os
import sys
import random
import numpy as np
import pandas as pd
import mlflow
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# 1. Tentukan tracking URI
#    - Di lokal: default ke http://127.0.0.1:5000/
#    - Di CI: dibaca dari environment variable MLFLOW_TRACKING_URI
tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000/")
mlflow.set_tracking_uri(tracking_uri)

# 2. Tentukan nama eksperimen
mlflow.set_experiment("Latihan Credit Scoring")

# 3. Baca parameter dari MLproject (jika ada)
n_estimators = int(sys.argv[1]) if len(sys.argv) > 1 else 505
max_depth = int(sys.argv[2]) if len(sys.argv) > 2 else 37
dataset_path = sys.argv[3] if len(sys.argv) > 3 else "train_pca.csv"

# 4. Baca dataset
data = pd.read_csv(dataset_path)

X_train, X_test, y_train, y_test = train_test_split(
    data.drop("Credit_Score", axis=1),
    data["Credit_Score"],
    random_state=42,
    test_size=0.2
)

# 5. Contoh input untuk dokumentasi model
input_example = X_train.iloc[0:5]

# 6. Mulai run MLflow
with mlflow.start_run():
    mlflow.autolog()

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=42
    )

    # Latih terlebih dahulu agar model yang disimpan sudah terlatih
    model.fit(X_train, y_train)

    # Simpan model dengan format skops yang aman
    mlflow.sklearn.log_model(
        sk_model=model,
        name="model",
        input_example=input_example,
        skops_trusted_types=["sklearn.tree._tree.Tree"]
    )

    # Evaluasi dan catat metrik
    accuracy = model.score(X_test, y_test)
    mlflow.log_metric("accuracy", accuracy)
