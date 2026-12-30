"""Rainfall prediction page that uses FastAPI when API_URL is configured."""

import os
from pathlib import Path

import joblib
import pandas as pd
import requests
import streamlit as st

from mlops_lab.general import predict_table
from mlops_lab.studio_ui import input_controls

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "custom_classification.joblib"

st.title("Rainfall Prediction — API Demonstration")
st.write(
    "Enter weather observations to estimate whether rain will occur tomorrow. "
    "When API_URL is configured, this page sends the request to FastAPI. "
    "Otherwise, it uses the same saved model locally."
)

if not MODEL_PATH.exists():
    st.error("The rainfall model is missing. Run the training command in README.md first.")
    st.stop()

bundle = joblib.load(MODEL_PATH)
info = bundle["info"]
api_url = os.getenv("API_URL", "").strip().rstrip("/")
if not api_url:
    try:
        api_url = str(st.secrets.get("API_URL", "")).strip().rstrip("/")
    except Exception:
        api_url = ""

with st.form("rainfall_prediction_form"):
    st.subheader("Weather inputs")
    row = input_controls(info["features"], "rainfall_api_demo")
    submitted = st.form_submit_button("Predict rainfall tomorrow", type="primary")

if submitted:
    try:
        if api_url:
            response = requests.post(
                f"{api_url}/predict/custom/classification", json=row, timeout=70
            )
            if response.status_code == 422:
                st.error(f"Invalid input: {response.json().get('details', response.text)}")
                st.stop()
            response.raise_for_status()
            result = response.json()
            source = f"FastAPI service: {api_url}"
            prediction = result["predicted_RainTomorrow"]
            confidence = float(result["confidence"])
            warnings = result.get("warnings", [])
        else:
            result = predict_table(bundle, pd.DataFrame([row])).iloc[0]
            prediction = str(result["predicted_RainTomorrow"])
            confidence = float(result["confidence"])
            warnings = []
            source = "Local saved model (API_URL is not configured)"

        if prediction == "Yes":
            st.warning(f"Prediction: Rain tomorrow (confidence {confidence:.1%})")
        else:
            st.success(f"Prediction: No rain tomorrow (confidence {confidence:.1%})")
        st.caption(source)
        for warning in warnings:
            st.warning(warning)
        st.info(
            "Educational model output only. It is not an official weather forecast "
            "or an emergency warning."
        )
    except requests.RequestException as error:
        st.error(f"Could not reach the FastAPI service: {error}")
