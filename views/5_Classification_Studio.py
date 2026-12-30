"""Classification studio configured with the Australian rainfall dataset."""

import streamlit as st

from mlops_lab.studio_ui import show_studio

st.title("Australian Rainfall Prediction")
st.write(
    "Use weather observations to predict whether rain will occur the following day. "
    "The Australian weather dataset is selected by default. You can also upload another "
    "CSV or Excel file."
)
st.caption("Target: RainTomorrow | Classes: Yes / No | Model selection metric: macro F1")
show_studio("classification")
