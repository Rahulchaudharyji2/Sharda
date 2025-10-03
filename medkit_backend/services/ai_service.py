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

def get_chatbot_response(profile, analysis, history, new_message, model_outputs):
    """
    Generate a chatbot response using Gemini based on profile, analysis, chat history, and new user message.
    Returns a string response.
    """
    # Build conversation context
    context = get_profile_summary_and_scores(profile, model_outputs)
    history_text = "\n".join([f"User: {msg['user']}\nBot: {msg['bot']}" for msg in history]) if history else ""
    analysis_json = json.dumps(analysis, ensure_ascii=False, indent=2)

    prompt = f"""
    आप एक AI हेल्थ असिस्टेंट हैं। रोगी के प्रोफ़ाइल, पिछले चैट इतिहास, और विश्लेषण रिपोर्ट के आधार पर, उपयोगकर्ता के नए सवाल का जवाब दें।
    
    --- PROFILE CONTEXT ---
    {context}
    
    --- ANALYSIS REPORT (JSON) ---
    {analysis_json}

    --- CHAT HISTORY ---
    {history_text}

    --- USER'S NEW QUESTION ---
    {new_message}

    कृपया जवाब को सरल, सहायक, और हिंदी/हिंग्लिश में दें। 
    """

    try:
        response = ai.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="text/plain",
            ),
        )
        return response.text.strip()
    except Exception as e:
        print(f"Gemini Chat API Error: {e}")
        return "माफ़ कीजिए, उत्तर देने में समस्या आई। कृपया फिर प्रयास करें।"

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