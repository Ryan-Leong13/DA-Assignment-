from fastapi import FastAPI
from pydantic import BaseModel
import joblib , json
import pandas as pd

app = FastAPI(title = 'Predictive Maintenance API')

xgb = joblib.load('xgb_model.joblib')
scaler = joblib.load('scaler.joblib')
le = joblib.load('label_encoder.joblib')

with open('congif.json') as f:
    config = json.load(f)

power_reference = config["power_reference"]
type_map = config["type_map"]
num_cols = config["num_cols"]
feature_columns = config["feature_columns"]

class SensorInput(BaseModel):
    Type: str
    Air_temperature: float
    Process_temperature: float
    Rotational_speed: float
    Torque: float
    Tool_wear: float

@app.get("/")
def root():
    return {"message": "Predictive Maintenance API is running"}

@app.post("/predict")
def predict(data : SensorInput):

    row = {
        'Type' : type_map[data.Type],
        "Air Temperature" : data.Air_temperature,
        "Process temperature": data.Process_temperature,
        "Rotational speed": data.Rotational_speed,
        "Torque": data.Torque,
        "Tool wear": data.Tool_wear,
    }

    row["Power"] = row["Torque"] * row["Rotational speed"] * (2 * 3.1415 / 60)
    row["Temp_diff"] = row["Process temperature"] - row["Air temperature"]
    row["Torque_wear_interaction"] = row["Torque"] * row["Tool wear"]
    row["Power_deviation"] = abs(row["Power"] - power_reference)

    input_df = pd.DataFrame([row])

    input_df[num_cols] = scaler.transform(input_df[num_cols])

    input_df = input_df[feature_columns]

    pred_encoded = xgb.predict(input_df)[0]
    pred_label = le.inverse_transform([pred_encoded])[0]

    probs = xgb.predict_proba(input_df)[0]
    confidence = float(probs[pred_encoded])

    return {
        "predicted_failure_type": pred_label,
        "confidence": round(confidence, 4)
    }
