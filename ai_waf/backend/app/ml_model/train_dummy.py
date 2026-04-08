import numpy as np
from sklearn.neural_network import MLPClassifier
import joblib
import shap
import os
from pathlib import Path

def train():
    print("Training dummy MLP model on dummy UNSW-NB15 features...")
    # Features: dur, spkts, dpkts, sbytes, dbytes, rate, sttl, dttl, sload, dload
    np.random.seed(42)
    X_dummy = np.random.rand(1000, 10) * 100
    # Create somewhat linear boundary just so it learns
    y_dummy = (X_dummy[:, 3] + X_dummy[:, 8] > 100).astype(int)

    model = MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=20, random_state=42)
    model.fit(X_dummy, y_dummy)

    print("Building SHAP explainer...")
    background = shap.kmeans(X_dummy, 10)
    explainer = shap.KernelExplainer(model.predict_proba, background)

    base_dir = Path(__file__).resolve().parent
    weights_dir = base_dir / "weights"
    os.makedirs(weights_dir, exist_ok=True)
    
    joblib.dump(model, weights_dir / "mlp_model.joblib")
    joblib.dump(explainer, weights_dir / "shap_explainer.joblib")
    
    print("Dummy model and explainer saved successfully at", weights_dir)

if __name__ == "__main__":
    import warnings
    warnings.filterwarnings('ignore')
    train()
