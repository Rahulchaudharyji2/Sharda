# medkit_backend/services/ai_service.py
import os
import json
from google import genai
from google.genai import types

# Gemini Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables.")

ai = genai.Client(api_key=GEMINI_API_KEY)
model_name = "gemini-2.5-flash" # तेज प्रतिक्रिया के लिए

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

    **INSTRUCTIONS FOR RISK ASSESSMENT:**
    1. Determine risk for conditions like Type 2 Diabetes, Cancer, or Heart Disease based on all factors (Family History, Lifestyle, AND the ML Scores).
    2. A risk score > 0.6 from *any* model points to a strong risk factor.
    """
    return context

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
        # Fallback in case of API error
        print(f"Gemini API Error: {e}")
        return {
            "patientOverview": "विश्लेषण में त्रुटि आई। कृपया लॉग देखें।",
            "detectedConditions": [],
            "lifestyleSummary": {"habitsToImprove": ["API त्रुटि"], "habitsToMaintain": ["API त्रुटि"]}
        }