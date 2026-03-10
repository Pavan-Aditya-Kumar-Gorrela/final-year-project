import tensorflow as tf

model = tf.keras.models.load_model("intrusion_detection_model.h5")

def predict_attack(features):
    prob = model.predict(features)[0][0]
    
    if prob > 0.8:
        attack_type = "High Risk Anomaly"
    elif prob > 0.6:
        attack_type = "Suspicious Traffic"
    else:
        attack_type = "Normal"
    
    return float(prob), attack_type