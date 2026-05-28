import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Example using a generic API endpoint or OpenAI. 
# You can swap this out with any health API or custom local ML script.
def generate_health_remarks(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    api_key = os.getenv("AI_API_KEY")
    
    # Mocking or calling an actual endpoint
    if not api_key:
        # Fallback local logic if API key isn't provided (great for reviewer safety)
        remarks = []
        if glucose > 125: remarks.append("High Glucose (Risk of Diabetes).")
        if cholesterol > 200: remarks.append("High Cholesterol risk.")
        if haemoglobin < 12.0: remarks.append("Low Haemoglobin (Anemia risk).")
        return " | ".join(remarks) if remarks else "Biometrics appear within normal ranges."

    # Example API Call structure:
    try:
        # Replace this with your preferred LLM or Medical API endpoint
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}"}
        payload = {
            "model": "gpt-4o-mini",
            "messages": [{
                "role": "user",
                "content": f"Provide a brief medical remark (max 2 sentences) for a patient with: Glucose: {glucose} mg/dL, Haemoglobin: {haemoglobin} g/dL, Cholesterol: {cholesterol} mg/dL."
            }]
        }
        response = requests.post(url, json=payload, headers=headers)
        return response.json()['choices'][0]['message']['content']
    except Exception as e:
        return f"AI evaluation temporarily unavailable. (Error: {str(e)})"