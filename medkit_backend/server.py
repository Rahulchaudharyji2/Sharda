import json
import os
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# CRITICAL FIX: Load environment variables FIRST before importing any modules 
# that rely on them (like ai_service).
load_dotenv()
import os
print("GEMINI_API_KEY loaded:", os.getenv("GEMINI_API_KEY"))

# Load your existing models
from models.risk_model import predict_risk
from models.genomics_model import get_dna_embedding
from models.nlp_model import analyze_notes
# Import the AI service functions
from services.ai_service import generate_ai_insights, get_chatbot_response 

# --- Flask setup ---
app = Flask(__name__)
CORS(app) # Frontend से कम्युनिकेशन के लिए
# --- End Flask setup ---

def preprocess_tabular_data(profile):
    """Converts a detailed profile to the input format for risk_model.predict_risk."""
    age = int(profile.get('age', 35))
    bmi = float(profile.get('bmi', 0))
    # 'current' -> 1, others -> 0 (based on your risk_model.py data)
    smoking = 1 if profile['lifestyle']['smoker'] == 'current' else 0 
    # Family history: 1 if any major risk is true, 0 otherwise
    family_history = 1 if any(profile['familyHistory'][key] for key in ['diabetes', 'breastCancer', 'heartDisease', 'colonCancer']) else 0

    return [age, bmi, smoking, family_history]


def calculate_ml_scores(profile, dna_data):
    """Central function to calculate all ML scores."""
    
    # --- 1. Tabular Risk Model (Lifestyle/Family) ---
    tabular_input = preprocess_tabular_data(profile)
    tabular_score = predict_risk(tabular_input)

    # --- 2. Genomic Risk Model (DNA) ---
    dna_score = 0.0 # Default to 0 if no DNA sequence is provided
    dna_sequence = dna_data.get('text', '')
    if dna_sequence:
        # Hugging Face model and score logic
        # NOTE: This uses the code you provided for model calculation
        try:
            emb = get_dna_embedding(dna_sequence)
            norm = np.linalg.norm(emb)
            # The sigmoid function to map the embedding norm to a risk score (0-1)
            dna_score = float(1/(1+np.exp(-(norm - 25)/10)))
        except Exception as e:
            print(f"Warning: Genomics model failed: {e}")

    # --- 3. Clinical Notes Model (NLP) ---
    notes_score = 0.0 # Default to 0 if no notes are provided
    notes_text = profile['clinical']['notes']
    if notes_text:
        # Hugging Face NLP model (BioBERT) and probability of class 1
        try:
            out = analyze_notes(notes_text)
            logits = np.array(out["logits"])[0]
            probs = np.exp(logits)/np.sum(np.exp(logits))
            notes_score = float(probs[1])
        except Exception as e:
            print(f"Warning: NLP model failed: {e}")

    return {
        "tabular_score": tabular_score,
        "dna_score": dna_score,
        "notes_score": notes_score,
    }


@app.route('/analyze', methods=['POST'])
def analyze_patient():
    try:
        data = request.json
        profile = data.get('profile')
        dna_data = data.get('dnaData', {})

        # Calculate all ML scores
        model_outputs = calculate_ml_scores(profile, dna_data)

        # Generate AI Insights (Gemini)
        insights = generate_ai_insights(profile, model_outputs) 

        return jsonify(insights)

    except Exception as e:
        print(f"An error occurred during analysis: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/chat', methods=['POST'])
def chat_patient():
    try:
        data = request.json
        profile = data.get('profile')
        analysis = data.get('analysis') # The structured JSON report
        history = data.get('history')   # Previous chat messages
        new_message = data.get('newMessage') # Current user message
        
        # We need a mock DNA data structure to ensure score calculation works consistently
        mock_dna_data = {"text": "ATCGTACGATCGTACGATCG"} 
        model_outputs = calculate_ml_scores(profile, mock_dna_data)
        
        # Get response from Gemini
        response_text = get_chatbot_response(profile, analysis, history, new_message, model_outputs)

        return jsonify({"response": response_text})

    except Exception as e:
        print(f"An error occurred during chat: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


if __name__ == '__main__':
    print("Pre-loading models for faster first request...")
    
    try:
        # Try to calculate scores once to force model loading
        # We need a dummy profile structure for initialization
        dummy_profile = {
            'age': 30, 'sex': 'female', 'height': 160, 'weight': 60, 'bmi': 23.4,
            'lifestyle': {'smoker': 'never', 'alcohol': 'rarely', 'exerciseFrequency': '3-4', 'diet': 'mixed', 'sleep': '6-8'},
            'familyHistory': {'diabetes': False, 'breastCancer': False, 'heartDisease': False, 'colonCancer': False, 'hypertension': False, 'alzheimers': False, 'celiac': False, 'prostateCancer': False, 'other': False, 'otherText': ''},
            'clinical': {'notes': 'No significant findings.', 'bloodSugar': 90, 'cholesterol': 180, 'bpSystolic': 120, 'bpDiastolic': 80}
        }
        calculate_ml_scores(dummy_profile, {"text": "ATCGTACGATCGTACGATCG"})
        print("Model pre-loading successful.")
    except Exception as e:
         print(f"Warning: Model pre-loading failed. This is expected on the first run if models are downloading or dependencies are missing: {e}")


    print("Initialization complete. Running server on http://localhost:5000")
    # use_reloader=False is important when loading heavy ML models
    app.run(port=5000, debug=True, use_reloader=False)
