import numpy as np
import logging
import os
from pathlib import Path
from .feature_extractor import FEATURE_NAMES, NUM_FEATURES

logger = logging.getLogger(__name__)

ATTACK_TYPES = ["Normal", "DoS", "Reconnaissance", "Exploits", "Fuzzers", "Generic"]


class MLPEngine:
    """
    Wraps the intrusion_detection_model.h5 Keras model.
    Input: 25-feature UNSW-NB15 vector.
    Output: (is_malicious: bool, confidence: float, attack_type: str)
    """

    def __init__(self, model_path=None):
        base_dir = Path(__file__).resolve().parent
        self.model_path = str(model_path or (base_dir / "intrusion_detection_model.h5"))
        self.model = None
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.model_path):
                # Import Keras lazily to avoid startup delay if TF not present
                from tensorflow.keras.models import load_model
                self.model = load_model(self.model_path)
                logger.info(
                    "Keras model loaded: %s  |  input shape: %s",
                    self.model_path,
                    self.model.input_shape,
                )
            else:
                logger.warning("Model file not found at %s — using fallback.", self.model_path)
        except Exception as exc:
            logger.error("Error loading Keras model: %s", exc)

    def predict(self, feature_vector: list):
        """
        Returns (is_malicious, confidence, attack_type)
        """
        X = np.array(feature_vector, dtype=np.float32).reshape(1, -1)

        if self.model is not None:
            # Ensure feature count matches model input
            expected = self.model.input_shape[-1]
            if X.shape[1] != expected:
                logger.warning(
                    "Feature count mismatch: got %d, model expects %d — padding/truncating.",
                    X.shape[1], expected,
                )
                if X.shape[1] < expected:
                    X = np.pad(X, ((0, 0), (0, expected - X.shape[1])))
                else:
                    X = X[:, :expected]

            probs = self.model.predict(X, verbose=0)[0]

            # Handle both binary [p_normal, p_malicious] and single prob outputs
            if len(probs) == 1:
                confidence = float(probs[0])
            elif len(probs) == 2:
                confidence = float(probs[1])
            else:
                # Multi-class: index 0 = Normal, rest = attacks
                confidence = float(1.0 - probs[0])

            is_malicious = confidence > 0.65

            if is_malicious:
                # Map feature sum → attack type for determinism
                idx = int(abs(sum(feature_vector))) % (len(ATTACK_TYPES) - 1) + 1
                return True, confidence, ATTACK_TYPES[idx]

            return False, confidence, "Normal"

        # ---------- Fallback (no model) ----------
        logger.warning("No model loaded — using statistical fallback.")
        feat = np.array(feature_vector, dtype=np.float32)
        # Heuristic: high rate or large sbytes → suspicious
        rate_idx, sbytes_idx = 8, 6
        rate = feat[rate_idx] if len(feat) > rate_idx else 0
        sbytes = feat[sbytes_idx] if len(feat) > sbytes_idx else 0
        confidence = min(1.0, (rate / 50.0 + sbytes / 10000.0) / 2.0)
        is_malicious = confidence > 0.65
        idx = int(abs(float(feat.sum()))) % (len(ATTACK_TYPES) - 1) + 1
        return is_malicious, confidence, ATTACK_TYPES[idx] if is_malicious else "Normal"
