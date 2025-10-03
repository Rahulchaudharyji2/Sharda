// src/services/analysisService.js

const API_URL = 'http://localhost:5000'; // Flask Backend URL

// Utility: Clean profile for sending to the backend
const cleanProfile = (profile) => ({
    ...profile,
    clinical: {
        ...profile.clinical,
        clinicalTestFile: null // File object cannot be JSON serialized
    }
});

export const generateAiInsights = async (profile, dnaData) => {
    
    try {
        const payload = {
            profile: cleanProfile(profile),
            dnaData: {
                text: dnaData.text, // DNA sequence text ही Backend को चाहिए
            }
        };

        const res = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const errorData = await res.json();
            throw new Error(errorData.error || "Backend से विश्लेषण के दौरान त्रुटि आई।");
        }
        
        const result = await res.json();
        return result;
    } catch (error) {
        console.error("Error calling analysis backend:", error);
        throw new Error(`विश्लेषण में विफलता: ${error.message}`);
    }
};

// --- NEW CHATBOT EXPORT ---
export const getChatbotResponse = async (profile, analysis, history, newMessage) => {
     try {
        const payload = {
            profile: cleanProfile(profile),
            analysis, // The full analysis result to give context to Gemini
            history,
            newMessage,
        };

        const res = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const errorData = await res.json();
            throw new Error(errorData.error || "Backend से चैटबॉट प्रतिक्रिया के दौरान त्रुटि आई।");
        }
        
        const result = await res.json();
        return result.response;
    } catch (error) {
        console.error("Error calling chat backend:", error);
        throw new Error(`चैट प्रतिक्रिया प्राप्त करने में विफलता: ${error.message}`);
    }
}
