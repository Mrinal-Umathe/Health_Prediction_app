import streamlit as st
import requests
from datetime import date

BACKEND_URL = "http://127.0.0.1:8000/records/"

st.set_page_config(page_title="Health Prediction Portal", layout="wide")
st.title("Patient Health Analytics Portal")

# Sidebar Form for Creating/Updating
st.sidebar.header("Patient Record Management")
with st.sidebar.form(key="patient_form", clear_on_submit=True):
    full_name = st.text_input("Full Name")
    dob = st.date_input("Date of Birth", max_value=date.today())
    email = st.text_input("Email Address")
    glucose = st.number_input("Glucose (mg/dL)", min_value=0.0, format="%.2f")
    haemoglobin = st.number_input("Haemoglobin (g/dL)", min_value=0.0, format="%.2f")
    cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=0.0, format="%.2f")
    
    submit_button = st.form_submit_button(label="Save Patient Record")

if submit_button:
    payload = {
        "full_name": full_name,
        "dob": str(dob),
        "email": email,
        "glucose": glucose,
        "haemoglobin": haemoglobin,
        "cholesterol": cholesterol
    }
    
    response = requests.post(BACKEND_URL, json=payload)
    if response.status_code == 201:
        st.sidebar.success("Record added successfully!")
    else:
        st.sidebar.error(f"Error: {response.json().get('detail')}")

# Displaying Dashboard Data (Read, Update & Delete Actions)
st.subheader("Existing Patient Records")
res = requests.get(BACKEND_URL)
if res.status_code == 200:
    records = res.json()
    if not records:
        st.info("No records found.")
    for rec in records:
        with st.expander(f"{rec['full_name']} (DOB: {rec['dob']})"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Email:** {rec['email']}")
                st.write(f"**Glucose:** {rec['glucose']} mg/dL")
                st.write(f"**Haemoglobin:** {rec['haemoglobin']} g/dL")
                st.write(f"**Cholesterol:** {rec['cholesterol']} mg/dL")
            with col2:
                st.info(f"**AI/ML Insights:**\n\n{rec['remarks']}")
            
            # Simple Inline Delete trigger
            if st.button(f"Delete Record #{rec['id']}", key=f"del_{rec['id']}"):
                del_res = requests.delete(f"{BACKEND_URL}{rec['id']}")
                if del_res.status_code == 200:
                    st.success("Deleted successfully! Refreshing...")
                    st.rerun()