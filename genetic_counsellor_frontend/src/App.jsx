// src/App.jsx
import React, { useState, useCallback } from 'react';
import { Header } from './components/Headers';
import { InputForm } from './components/InputForm';
import { FileUpload } from './components/FileUpload';
import { Dashboard } from './components/Dashboard';
import { Spinner } from './components/Spinner';
import { generateAiInsights } from './services/analysisService';
import { initialProfile } from './utils/defaultProfile'; // Import helper

const App = () => {
  const [profile, setProfile] = useState(initialProfile);
  const [dnaData, setDnaData] = useState({ file: null, text: '' });
  const [analysisResult, setAnalysisResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleProfileSubmit = (data) => {
    setProfile(data);
  };

  const handleDataChange = (data) => {
    setDnaData(data);
  };
  
  const handleStartOver = () => {
    setProfile(initialProfile);
    setDnaData({ file: null, text: '' });
    setAnalysisResult(null);
    setIsLoading(false);
    setError(null);
  }

  const isAnalysisDisabled = !profile.age || (!dnaData.file && !dnaData.text);

  const handleAnalysis = useCallback(async () => {
    if (isAnalysisDisabled) {
      setError('कृपया फ़ॉर्म भरें और DNA डेटा (फ़ाइल या सीक्वेंस) प्रदान करें।');
      return;
    }

    setIsLoading(true);
    setError(null);
    setAnalysisResult(null);

    try {
      // Calls the new JS service which calls the Python backend
      const insights = await generateAiInsights(profile, dnaData);
      setAnalysisResult(insights);

    } catch (err) {
      console.error("Error during analysis:", err);
      setError(err.message || 'विश्लेषण के दौरान कोई त्रुटि आई। कृपया Backend कंसोल देखें।');
    } finally {
      setIsLoading(false);
    }
  }, [profile, dnaData, isAnalysisDisabled]);

  return (
    <div className="min-h-screen bg-gray-50 text-gray-800 font-sans">
      <Header />
      <main className="container mx-auto p-4 md:p-8">
        {!analysisResult && !isLoading && (
          <div className="max-w-4xl mx-auto">
            {/* ... rest of the form UI ... */}
            <div className="bg-white p-8 rounded-xl shadow-md space-y-8">
              {/* NOTE: You will need to convert InputForm.tsx and FileUpload.tsx to .jsx */}
              <InputForm onSubmit={handleProfileSubmit} /> 
              <FileUpload onDataChange={handleDataChange} />
              
              {error && <p className="text-red-500 text-center">{error}</p>}

              <div className="text-center pt-4">
                <button
                  onClick={handleAnalysis}
                  disabled={isAnalysisDisabled || isLoading}
                  className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white font-bold py-3 px-12 rounded-lg text-lg transition duration-300 ease-in-out transform hover:scale-105 disabled:transform-none"
                >
                  {isLoading ? 'विश्लेषण हो रहा है...' : 'Analyze My Risk'}
                </button>
              </div>
            </div>
          </div>
        )}

        {isLoading && <Spinner />}

        {analysisResult && !isLoading && profile && (
          <Dashboard result={analysisResult} profile={profile} onStartOver={handleStartOver} />
        )}
      </main>
    </div>
  );
};

export default App;