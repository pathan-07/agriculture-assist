import requests
import json
import base64
import os
import pytest
import uuid
from dotenv import load_dotenv
import logging
from PIL import Image
import io

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv('/app/backend/.env')

# Get backend URL from frontend .env
with open('/app/frontend/.env', 'r') as f:
    for line in f:
        if line.startswith('REACT_APP_BACKEND_URL='):
            BACKEND_URL = line.strip().split('=')[1].strip('"\'')
            break

# Ensure the URL doesn't have quotes
BACKEND_URL = BACKEND_URL.strip('"\'')
API_URL = f"{BACKEND_URL}/api"

print(f"Testing against API URL: {API_URL}")

# Test data
TEST_CROP_TYPES = ["wheat", "rice", "corn", "tomato"]
TEST_LOCATIONS = ["Delhi", "Mumbai", "Punjab"]
TEST_PROBLEMS = [
    "My wheat crop has yellow leaves",
    "पत्ते पीले हो रहे हैं"  # Hindi: Leaves are turning yellow
]

# Helper function to create a base64 test image
def create_test_image():
    # Create a simple test image (red square)
    img = Image.new('RGB', (100, 100), color='red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_byte_arr = img_byte_arr.getvalue()
    
    # Convert to base64
    base64_encoded = base64.b64encode(img_byte_arr).decode('utf-8')
    return f"data:image/jpeg;base64,{base64_encoded}"

# Test root endpoint
def test_root_endpoint():
    response = requests.get(f"{API_URL}/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "KrishiMitra" in data["message"]
    print("✅ Root endpoint test passed")

# Test Google Gemini Integration Setup
def test_gemini_integration():
    # We'll test this indirectly through the text analysis endpoint
    # since there's no direct endpoint to test just the Gemini integration
    response = requests.post(
        f"{API_URL}/analyze-text",
        json={
            "text": "Test message for Gemini integration",
            "crop_type": "wheat",
            "language": "english"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "analysis" in data
    assert len(data["analysis"]) > 0
    print("✅ Google Gemini Integration test passed")

# Test Text Analysis API - English
def test_text_analysis_english():
    response = requests.post(
        f"{API_URL}/analyze-text",
        json={
            "text": "My wheat crop has yellow leaves and some black spots",
            "crop_type": "wheat",
            "language": "english",
            "location": "Delhi"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "analysis" in data
    assert "sentiment" in data
    assert "problem_id" in data
    assert len(data["analysis"]) > 0
    print("✅ Text Analysis API (English) test passed")

# Test Text Analysis API - Hindi
def test_text_analysis_hindi():
    response = requests.post(
        f"{API_URL}/analyze-text",
        json={
            "text": "मेरे गेहूं के पौधों के पत्ते पीले हो रहे हैं",  # My wheat plant leaves are turning yellow
            "crop_type": "wheat",
            "language": "hindi",
            "location": "Punjab"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "analysis" in data
    assert "sentiment" in data
    assert "problem_id" in data
    assert len(data["analysis"]) > 0
    print("✅ Text Analysis API (Hindi) test passed")

# Test Image Analysis API
def test_image_analysis():
    # Create a test image
    base64_image = create_test_image()
    
    response = requests.post(
        f"{API_URL}/analyze-image",
        json={
            "image_data": base64_image,
            "crop_type": "wheat",
            "location": "Delhi"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "analysis" in data
    assert "problem_id" in data
    assert len(data["analysis"]) > 0
    print("✅ Image Analysis API test passed")

# Test Voice Analysis API
def test_voice_analysis():
    # For voice analysis, we're just sending the transcribed text
    response = requests.post(
        f"{API_URL}/analyze-voice",
        json={
            "voice_text": "My rice plants are showing signs of water stress",
            "crop_type": "rice",
            "language": "english",
            "location": "Mumbai"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "analysis" in data
    assert "sentiment" in data
    assert "problem_id" in data
    assert len(data["analysis"]) > 0
    print("✅ Voice Analysis API test passed")

# Test Location Recommendations API
def test_location_recommendations():
    response = requests.post(
        f"{API_URL}/location-recommendations",
        json={
            "latitude": 28.6139,  # Delhi coordinates
            "longitude": 77.2090,
            "crop_type": "wheat"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "recommendations" in data
    assert "location" in data
    assert len(data["recommendations"]) > 0
    print("✅ Location Recommendations API test passed")

# Test Chat API - Single message
def test_chat_single_message():
    session_id = str(uuid.uuid4())
    response = requests.post(
        f"{API_URL}/chat",
        json={
            "session_id": session_id,
            "message": "What are the best practices for growing wheat?",
            "language": "english"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert data["session_id"] == session_id
    assert len(data["response"]) > 0
    print("✅ Chat API (Single Message) test passed")
    return session_id

# Test Chat API - Conversation (multiple messages)
def test_chat_conversation():
    # First message
    session_id = str(uuid.uuid4())
    response1 = requests.post(
        f"{API_URL}/chat",
        json={
            "session_id": session_id,
            "message": "How do I deal with aphids on my tomato plants?",
            "language": "english"
        }
    )
    assert response1.status_code == 200
    
    # Follow-up message in the same session
    response2 = requests.post(
        f"{API_URL}/chat",
        json={
            "session_id": session_id,
            "message": "Are there any organic solutions?",
            "language": "english"
        }
    )
    assert response2.status_code == 200
    data = response2.json()
    assert "response" in data
    assert len(data["response"]) > 0
    print("✅ Chat API (Conversation) test passed")

# Test Chat History API
def test_chat_history():
    # Create a session with messages
    session_id = str(uuid.uuid4())
    
    # Send a couple of messages
    requests.post(
        f"{API_URL}/chat",
        json={
            "session_id": session_id,
            "message": "What fertilizer is best for corn?",
            "language": "english"
        }
    )
    
    requests.post(
        f"{API_URL}/chat",
        json={
            "session_id": session_id,
            "message": "When should I apply it?",
            "language": "english"
        }
    )
    
    # Get chat history
    response = requests.get(f"{API_URL}/chat-history/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2  # Should have our 2 messages
    print("✅ Chat History API test passed")

# Test Problems API
def test_problems_api():
    response = requests.get(f"{API_URL}/problems")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # We should have at least the problems we created in previous tests
    assert len(data) > 0
    print("✅ Problems API test passed")

# Run all tests
if __name__ == "__main__":
    print("Starting KrishiMitra Backend API Tests...")
    
    try:
        test_root_endpoint()
        test_gemini_integration()
        test_text_analysis_english()
        test_text_analysis_hindi()
        test_image_analysis()
        test_voice_analysis()
        test_location_recommendations()
        session_id = test_chat_single_message()
        test_chat_conversation()
        test_chat_history()
        test_problems_api()
        
        print("\n🎉 All tests passed successfully! The KrishiMitra backend is working correctly.")
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        raise