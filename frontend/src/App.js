import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [activeTab, setActiveTab] = useState('text');
  const [language, setLanguage] = useState('english');
  const [location, setLocation] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  
  // Text Input State
  const [textInput, setTextInput] = useState('');
  const [cropType, setCropType] = useState('');
  const [farmerName, setFarmerName] = useState('');
  
  // Voice Input State
  const [isListening, setIsListening] = useState(false);
  const [voiceText, setVoiceText] = useState('');
  const [recognition, setRecognition] = useState(null);
  
  // Image Input State
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  
  // Chat State
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const chatEndRef = useRef(null);

  // Initialize session and voice recognition
  useEffect(() => {
    setSessionId(generateSessionId());
    initializeVoiceRecognition();
    getCurrentLocation();
  }, []);

  const generateSessionId = () => {
    return 'session_' + Math.random().toString(36).substr(2, 9);
  };

  const initializeVoiceRecognition = () => {
    if ('webkitSpeechRecognition' in window) {
      const recognition = new window.webkitSpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = language === 'hindi' ? 'hi-IN' : 'en-US';
      
      recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setVoiceText(transcript);
        setIsListening(false);
      };
      
      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
      };
      
      recognition.onend = () => {
        setIsListening(false);
      };
      
      setRecognition(recognition);
    }
  };

  const getCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLocation({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude
          });
        },
        (error) => {
          console.error('Error getting location:', error);
        }
      );
    }
  };

  const startListening = () => {
    if (recognition) {
      recognition.lang = language === 'hindi' ? 'hi-IN' : 'en-US';
      recognition.start();
      setIsListening(true);
    }
  };

  const stopListening = () => {
    if (recognition) {
      recognition.stop();
      setIsListening(false);
    }
  };

  const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (file) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onload = (e) => {
        setImagePreview(e.target.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const analyzeText = async () => {
    if (!textInput.trim() || !cropType.trim()) {
      alert('Please enter both crop type and problem description');
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API}/analyze-text`, {
        text: textInput,
        crop_type: cropType,
        language: language,
        location: location ? `${location.latitude}, ${location.longitude}` : null
      });

      setResults({
        type: 'text',
        data: response.data
      });
    } catch (error) {
      console.error('Error analyzing text:', error);
      alert('Error analyzing text. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const analyzeVoice = async () => {
    if (!voiceText.trim() || !cropType.trim()) {
      alert('Please record voice message and enter crop type');
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API}/analyze-voice`, {
        voice_text: voiceText,
        crop_type: cropType,
        language: language,
        location: location ? `${location.latitude}, ${location.longitude}` : null
      });

      setResults({
        type: 'voice',
        data: response.data
      });
    } catch (error) {
      console.error('Error analyzing voice:', error);
      alert('Error analyzing voice. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const analyzeImage = async () => {
    if (!selectedImage || !cropType.trim()) {
      alert('Please upload an image and enter crop type');
      return;
    }

    setIsLoading(true);
    try {
      const reader = new FileReader();
      reader.onload = async (e) => {
        const imageData = e.target.result;
        
        const response = await axios.post(`${API}/analyze-image`, {
          image_data: imageData,
          crop_type: cropType,
          location: location ? `${location.latitude}, ${location.longitude}` : null
        });

        setResults({
          type: 'image',
          data: response.data
        });
        setIsLoading(false);
      };
      reader.readAsDataURL(selectedImage);
    } catch (error) {
      console.error('Error analyzing image:', error);
      alert('Error analyzing image. Please try again.');
      setIsLoading(false);
    }
  };

  const getLocationRecommendations = async () => {
    if (!location || !cropType.trim()) {
      alert('Please enable location and enter crop type');
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API}/location-recommendations`, {
        latitude: location.latitude,
        longitude: location.longitude,
        crop_type: cropType
      });

      setResults({
        type: 'location',
        data: response.data
      });
    } catch (error) {
      console.error('Error getting location recommendations:', error);
      alert('Error getting location recommendations. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;

    const userMessage = chatInput;
    setChatInput('');
    setChatMessages(prev => [...prev, { type: 'user', message: userMessage }]);

    try {
      const response = await axios.post(`${API}/chat`, {
        session_id: sessionId,
        message: userMessage,
        language: language
      });

      setChatMessages(prev => [...prev, { type: 'bot', message: response.data.response }]);
    } catch (error) {
      console.error('Error sending chat message:', error);
      setChatMessages(prev => [...prev, { type: 'bot', message: 'Sorry, I encountered an error. Please try again.' }]);
    }
  };

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatMessages]);

  const TabButton = ({ tab, label, icon }) => (
    <button
      onClick={() => setActiveTab(tab)}
      className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all duration-200 ${
        activeTab === tab
          ? 'bg-green-600 text-white shadow-lg'
          : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
      }`}
    >
      <span className="text-lg">{icon}</span>
      <span className="font-medium">{label}</span>
    </button>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50">
      {/* Header */}
      <header className="bg-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-green-600 rounded-full flex items-center justify-center">
                <span className="text-white font-bold text-lg">🌾</span>
              </div>
              <h1 className="text-2xl font-bold text-gray-900">KrishiMitra</h1>
            </div>
            <div className="flex items-center space-x-4">
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500"
              >
                <option value="english">English</option>
                <option value="hindi">हिंदी</option>
              </select>
              {location && (
                <div className="text-sm text-gray-600">
                  📍 Location detected
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="bg-gradient-to-r from-green-600 to-blue-600 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h2 className="text-4xl font-bold mb-4">
              {language === 'hindi' ? 'AI-संचालित कृषि सलाहकार' : 'AI-Powered Agriculture Advisory'}
            </h2>
            <p className="text-xl mb-8">
              {language === 'hindi' 
                ? 'फसल की समस्याओं का विश्लेषण करें, रोग का पता लगाएं और विशेषज्ञ सलाह प्राप्त करें'
                : 'Analyze crop problems, detect diseases, and get expert advice'}
            </p>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
              <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6">
                <img src="https://images.unsplash.com/photo-1720071702672-d18c69cb475c" alt="Smart Farming" className="w-full h-40 object-cover rounded-lg mb-4" />
                <h3 className="text-lg font-semibold mb-2">Smart Technology</h3>
                <p className="text-sm opacity-90">AI-powered crop analysis and recommendations</p>
              </div>
              <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6">
                <img src="https://images.pexels.com/photos/5878507/pexels-photo-5878507.jpeg" alt="Disease Detection" className="w-full h-40 object-cover rounded-lg mb-4" />
                <h3 className="text-lg font-semibold mb-2">Disease Detection</h3>
                <p className="text-sm opacity-90">Upload photos for instant disease diagnosis</p>
              </div>
              <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6">
                <img src="https://images.pexels.com/photos/25284329/pexels-photo-25284329.jpeg" alt="Mobile Support" className="w-full h-40 object-cover rounded-lg mb-4" />
                <h3 className="text-lg font-semibold mb-2">Mobile Support</h3>
                <p className="text-sm opacity-90">Voice input and multilingual support</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Input Section */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-xl shadow-lg p-6">
              {/* Tab Navigation */}
              <div className="flex flex-wrap gap-2 mb-6">
                <TabButton tab="text" label={language === 'hindi' ? 'टेक्स्ट' : 'Text'} icon="📝" />
                <TabButton tab="voice" label={language === 'hindi' ? 'आवाज' : 'Voice'} icon="🎤" />
                <TabButton tab="image" label={language === 'hindi' ? 'छवि' : 'Image'} icon="📸" />
                <TabButton tab="location" label={language === 'hindi' ? 'स्थान' : 'Location'} icon="📍" />
                <TabButton tab="chat" label={language === 'hindi' ? 'चैट' : 'Chat'} icon="💬" />
              </div>

              {/* Common Fields */}
              <div className="mb-6">
                <input
                  type="text"
                  placeholder={language === 'hindi' ? 'फसल का प्रकार (जैसे: गेहूं, धान, मक्का)' : 'Crop Type (e.g., Wheat, Rice, Corn)'}
                  value={cropType}
                  onChange={(e) => setCropType(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 text-lg"
                />
              </div>

              {/* Text Input Tab */}
              {activeTab === 'text' && (
                <div className="space-y-4">
                  <textarea
                    placeholder={language === 'hindi' ? 'अपनी फसल की समस्या का विवरण दें...' : 'Describe your crop problem...'}
                    value={textInput}
                    onChange={(e) => setTextInput(e.target.value)}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 text-lg"
                    rows="6"
                  />
                  <button
                    onClick={analyzeText}
                    disabled={isLoading}
                    className="w-full bg-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  >
                    {isLoading ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                        <span>{language === 'hindi' ? 'विश्लेषण कर रहे हैं...' : 'Analyzing...'}</span>
                      </>
                    ) : (
                      <span>{language === 'hindi' ? 'समस्या का विश्लेषण करें' : 'Analyze Problem'}</span>
                    )}
                  </button>
                </div>
              )}

              {/* Voice Input Tab */}
              {activeTab === 'voice' && (
                <div className="space-y-4">
                  <div className="text-center">
                    <button
                      onClick={isListening ? stopListening : startListening}
                      disabled={isLoading}
                      className={`w-32 h-32 rounded-full flex items-center justify-center text-6xl transition-all duration-200 ${
                        isListening
                          ? 'bg-red-500 text-white animate-pulse'
                          : 'bg-green-600 text-white hover:bg-green-700'
                      }`}
                    >
                      {isListening ? '🔴' : '🎤'}
                    </button>
                    <p className="mt-4 text-gray-600">
                      {isListening
                        ? (language === 'hindi' ? 'सुन रहे हैं...' : 'Listening...')
                        : (language === 'hindi' ? 'रिकॉर्ड करने के लिए टैप करें' : 'Tap to record')
                      }
                    </p>
                  </div>
                  {voiceText && (
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <p className="text-gray-700"><strong>{language === 'hindi' ? 'रिकॉर्ड किया गया:' : 'Recorded:'}</strong> {voiceText}</p>
                    </div>
                  )}
                  <button
                    onClick={analyzeVoice}
                    disabled={isLoading || !voiceText}
                    className="w-full bg-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  >
                    {isLoading ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                        <span>{language === 'hindi' ? 'विश्लेषण कर रहे हैं...' : 'Analyzing...'}</span>
                      </>
                    ) : (
                      <span>{language === 'hindi' ? 'आवाज का विश्लेषण करें' : 'Analyze Voice'}</span>
                    )}
                  </button>
                </div>
              )}

              {/* Image Input Tab */}
              {activeTab === 'image' && (
                <div className="space-y-4">
                  <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleImageUpload}
                      className="hidden"
                      id="image-upload"
                    />
                    <label htmlFor="image-upload" className="cursor-pointer">
                      {imagePreview ? (
                        <img src={imagePreview} alt="Preview" className="max-w-full h-64 object-contain mx-auto rounded-lg" />
                      ) : (
                        <div className="text-gray-500">
                          <div className="text-6xl mb-4">📸</div>
                          <p className="text-lg">{language === 'hindi' ? 'फसल की फोटो अपलोड करें' : 'Upload crop photo'}</p>
                          <p className="text-sm mt-2">{language === 'hindi' ? 'क्लिक करें या यहाँ छवि खींचें' : 'Click or drag image here'}</p>
                        </div>
                      )}
                    </label>
                  </div>
                  <button
                    onClick={analyzeImage}
                    disabled={isLoading || !selectedImage}
                    className="w-full bg-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  >
                    {isLoading ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                        <span>{language === 'hindi' ? 'विश्लेषण कर रहे हैं...' : 'Analyzing...'}</span>
                      </>
                    ) : (
                      <span>{language === 'hindi' ? 'छवि का विश्लेषण करें' : 'Analyze Image'}</span>
                    )}
                  </button>
                </div>
              )}

              {/* Location Tab */}
              {activeTab === 'location' && (
                <div className="space-y-4">
                  <div className="text-center">
                    <div className="text-6xl mb-4">📍</div>
                    <p className="text-lg text-gray-700 mb-4">
                      {language === 'hindi' ? 'स्थान-आधारित सिफारिशें' : 'Location-based Recommendations'}
                    </p>
                    {location ? (
                      <div className="bg-green-50 p-4 rounded-lg">
                        <p className="text-green-800">
                          {language === 'hindi' ? 'स्थान मिल गया!' : 'Location detected!'}
                        </p>
                        <p className="text-sm text-gray-600 mt-1">
                          {language === 'hindi' ? 'अक्षांश:' : 'Latitude:'} {location.latitude.toFixed(4)}, 
                          {language === 'hindi' ? ' देशांतर:' : ' Longitude:'} {location.longitude.toFixed(4)}
                        </p>
                      </div>
                    ) : (
                      <div className="bg-yellow-50 p-4 rounded-lg">
                        <p className="text-yellow-800">
                          {language === 'hindi' ? 'स्थान की अनुमति दें' : 'Please allow location access'}
                        </p>
                      </div>
                    )}
                  </div>
                  <button
                    onClick={getLocationRecommendations}
                    disabled={isLoading || !location}
                    className="w-full bg-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  >
                    {isLoading ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                        <span>{language === 'hindi' ? 'सिफारिशें प्राप्त कर रहे हैं...' : 'Getting recommendations...'}</span>
                      </>
                    ) : (
                      <span>{language === 'hindi' ? 'स्थानीय सिफारिशें पाएं' : 'Get Local Recommendations'}</span>
                    )}
                  </button>
                </div>
              )}

              {/* Chat Tab */}
              {activeTab === 'chat' && (
                <div className="space-y-4">
                  <div className="h-96 bg-gray-50 rounded-lg p-4 overflow-y-auto">
                    {chatMessages.length === 0 ? (
                      <div className="text-center text-gray-500 mt-8">
                        <div className="text-4xl mb-4">💬</div>
                        <p>{language === 'hindi' ? 'KrishiMitra से चैट करें' : 'Chat with KrishiMitra'}</p>
                      </div>
                    ) : (
                      chatMessages.map((msg, index) => (
                        <div key={index} className={`mb-4 ${msg.type === 'user' ? 'text-right' : 'text-left'}`}>
                          <div className={`inline-block p-3 rounded-lg max-w-xs ${
                            msg.type === 'user' 
                              ? 'bg-green-600 text-white' 
                              : 'bg-white text-gray-800 border'
                          }`}>
                            <p className="text-sm">{msg.message}</p>
                          </div>
                        </div>
                      ))
                    )}
                    <div ref={chatEndRef} />
                  </div>
                  <div className="flex space-x-2">
                    <input
                      type="text"
                      value={chatInput}
                      onChange={(e) => setChatInput(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && sendChatMessage()}
                      placeholder={language === 'hindi' ? 'अपना प्रश्न यहाँ टाइप करें...' : 'Type your question here...'}
                      className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500"
                    />
                    <button
                      onClick={sendChatMessage}
                      disabled={!chatInput.trim()}
                      className="bg-green-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {language === 'hindi' ? 'भेजें' : 'Send'}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Results Section */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-lg p-6 sticky top-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">
                {language === 'hindi' ? 'परिणाम' : 'Results'}
              </h3>
              {results ? (
                <div className="space-y-4">
                  <div className="bg-green-50 p-4 rounded-lg">
                    <h4 className="font-semibold text-green-800 mb-2">
                      {language === 'hindi' ? 'AI विश्लेषण' : 'AI Analysis'}
                    </h4>
                    <div className="text-sm text-green-700 whitespace-pre-wrap">
                      {results.data.analysis}
                    </div>
                  </div>
                  {results.data.sentiment && (
                    <div className="bg-blue-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-blue-800 mb-2">
                        {language === 'hindi' ? 'भावना विश्लेषण' : 'Sentiment Analysis'}
                      </h4>
                      <div className="text-sm text-blue-700 whitespace-pre-wrap">
                        {results.data.sentiment}
                      </div>
                    </div>
                  )}
                  {results.data.recommendations && (
                    <div className="bg-purple-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-purple-800 mb-2">
                        {language === 'hindi' ? 'सिफारिशें' : 'Recommendations'}
                      </h4>
                      <div className="text-sm text-purple-700 whitespace-pre-wrap">
                        {results.data.recommendations}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center text-gray-500 py-8">
                  <div className="text-4xl mb-4">🌾</div>
                  <p>{language === 'hindi' ? 'विश्लेषण के लिए डेटा दर्ज करें' : 'Enter data for analysis'}</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-white py-8 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-lg mb-2">
              {language === 'hindi' ? 'KrishiMitra - AI-संचालित कृषि सहायक' : 'KrishiMitra - AI-Powered Agriculture Assistant'}
            </p>
            <p className="text-gray-400">
              {language === 'hindi' ? 'किसानों के लिए बनाया गया' : 'Built for farmers'}
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;