import os
import json
import numpy as np
from google import genai
from google.genai import types

# Gemini Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    # We remove this to avoid stopping the script here,
    # as server.py loads the env first.
    pass 

ai = genai.Client(api_key=GEMINI_API_KEY)
model_name = "gemini-2.5-flash" # तेज प्रतिक्रिया के लिए

# --- (get_profile_summary_and_scores function remains the same) ---
def get_profile_summary_and_scores(profile, model_outputs):
    """Generates the context for the Gemini model."""
    
    # Simple summary of family history
    family_summary = [
        key for key, value in profile.get('familyHistory', {}).items()
        if value is True and key not in ['other', 'otherText']
    ]
    other_history = profile['familyHistory']['otherText'] if profile['familyHistory']['other'] else 'None'
    
    # Simplified lab values
    lab_values = [
        f"Blood Sugar: {profile['clinical']['bloodSugar']} mg/dL" if profile['clinical'].get('bloodSugar') else '',
        f"Cholesterol: {profile['clinical']['cholesterol']} mg/dL" if profile['clinical'].get('cholesterol') else '',
    ]
    lab_values_summary = '\n- '.join(filter(None, lab_values))

    # Construct the full context
    context = f"""
    --- PATIENT PROFILE ---
    - Age: {profile['age']} | Sex: {profile['sex']} | BMI: {profile['bmi'] if profile['bmi'] > 0 else 'N/A'}
    - Lifestyle: Smoker: {profile['lifestyle']['smoker']}, Alcohol: {profile['lifestyle']['alcohol']}, Exercise: {profile['lifestyle']['exerciseFrequency']}x/week
    - Family History (Reported): {', '.join(family_summary) or 'None reported'}
    - Clinical Notes: '{profile['clinical']['notes'] or 'None provided.'}'
    {f'- Lab Values:\n- {lab_values_summary}' if lab_values_summary else ''}

    --- MACHINE LEARNING MODEL SCORES (0.0 to 1.0) ---
    - Tabular (Lifestyle/Family) Risk Score: {model_outputs['tabular_score']:.4f}
    - DNA (Genomic) Risk Score: {model_outputs['dna_score']:.4f} (Used if not None)
    - Clinical Notes (NLP) Risk Score: {model_outputs['notes_score']:.4f} (Used if not None)
    """
    return context

# --- (generate_ai_insights function remains the same) ---
def generate_ai_insights(profile, model_outputs):
    """Generates the final structured report JSON using the Gemini API."""
    context = get_profile_summary_and_scores(profile, model_outputs)

    # Output Schema based on your original 'types.ts' for structured JSON
    analysis_result_schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            "patientOverview": types.Schema(type=types.Type.STRING),
            "detectedConditions": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "diseaseName": types.Schema(type=types.Type.STRING),
                        "patientRisk": types.Schema(type=types.Type.NUMBER, description="0-100%"),
                        "averageRisk": types.Schema(type=types.Type.NUMBER, description="0-100%"),
                        "riskLevel": types.Schema(type=types.Type.STRING, enum=['High', 'Moderate', 'Low']),
                        "contributingFactors": types.Schema(type=types.Type.ARRAY, items=types.Type.STRING),
                        "recommendations": types.Schema(type=types.Type.ARRAY, items=types.Type.STRING),
                    },
                    required=['diseaseName', 'patientRisk', 'averageRisk', 'riskLevel', 'contributingFactors', 'recommendations']
                )
            ),
            "lifestyleSummary": types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "habitsToImprove": types.Schema(type=types.Type.ARRAY, items=types.Type.STRING),
                    "habitsToMaintain": types.Schema(type=types.Type.ARRAY, items=types.Type.STRING),
                },
                required=['habitsToImprove', 'habitsToMaintain']
            )
        },
        required=['patientOverview', 'detectedConditions', 'lifestyleSummary'],
    )

    prompt = f"""
        आप एक AI जेनेटिक काउंसलर हैं। रोगी के प्रोफ़ाइल और दिए गए मॉडल स्कोर के आधार पर, आपको एक सरल, हिंदी (या हिंग्लिश) JSON रिपोर्ट बनानी होगी।

        **CONTEXT:**
        {context}

        **कार्य:**
        केवल उन रोगों को शामिल करें जिनके लिए स्पष्ट जोखिम कारक (परिवार का इतिहास, ख़राब जीवनशैली, या उच्च ML स्कोर) मौजूद हैं। JSON को कड़ाई से स्कीमा के अनुसार तैयार करें।
    """
    
    try:
        response = ai.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=analysis_result_schema,
            ),
        )
        return json.loads(response.text.strip())

    except Exception as e:
        print(f"Gemini API Error: {e}")
        # Return a structured error response for the frontend
        return {
            "patientOverview": f"विश्लेषण में त्रुटि: {str(e)}",
            "detectedConditions": [],
            "lifestyleSummary": {"habitsToImprove": ["API त्रुटि"], "habitsToMaintain": ["API त्रुटि"]}
        }

# --- NEW CHATBOT FUNCTION ---
def get_chatbot_response(profile, analysis, history, new_message, model_outputs):
    """Generates the chatbot response using Gemini chat API."""
    
    # Generate context from the analysis and profile
    detectedConditionsSummary = analysis['detectedConditions']
    
    context = f"""
        आप एक दोस्ताना और मददगार AI हेल्थ असिस्टेंट हैं। आपका उद्देश्य उपयोगकर्ता की जेनेटिक और लाइफस्टाइल स्वास्थ्य रिपोर्ट के बारे में सवालों का जवाब देना है।
        आपको अपने उत्तर पूरी तरह से निम्नलिखित रोगी डेटा और विश्लेषण परिणामों पर आधारित करने होंगे। सामान्य सलाह न दें।
        अपने उत्तरों को संक्षिप्त, सहानुभूतिपूर्ण (empathetic), और समझने में आसान रखें।

        --- रोगी संदर्भ (PATIENT CONTEXT) ---
        - रोगी का अवलोकन: {analysis['patientOverview']}
        - जोखिम स्कोर (ML Scores): Tabular: {model_outputs['tabular_score']:.4f}, DNA: {model_outputs['dna_score']:.4f}, Notes: {model_outputs['notes_score']:.4f}
        
        विश्लेषण किए गए जोखिम और सिफारिशें:
        {json.dumps(detectedConditionsSummary, indent=2, ensure_ascii=False)}

        जीवनशैली सारांश (LIFESTYLE SUMMARY):
        - सुधारने की आदतें: {analysis['lifestyleSummary']['habitsToImprove']}
        - बनाए रखने की आदतें: {analysis['lifestyleSummary']['habitsToMaintain']}
        
        --- संदर्भ समाप्त (END CONTEXT) ---
    """

    # Convert frontend history format to Gemini API format
    chat_history = [{'role': msg['role'], 'parts': [{'text': msg['text']}]} for msg in history]

    try:
        chat = ai.chats.create(
            model=model_name,
            config=types.GenerateContentConfig(system_instruction=context),
            history=chat_history,
        )

        response = chat.send_message(new_message)
        return response.text

    except Exception as e:
        print(f"Error calling Gemini API for chatbot: {e}")
        return "क्षमा करें, मैं इस समय उत्तर नहीं दे सकता। कृपया बाद में प्रयास करें।"
