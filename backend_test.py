import requests
import json
import base64
import os
import uuid
from PIL import Image
import io
import time
import sys

# Get the backend URL from frontend/.env
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.strip().split('=')[1].strip('"\'')
    except Exception as e:
        print(f"Error reading REACT_APP_BACKEND_URL: {e}")
        return None

# Use the backend URL from frontend/.env
BACKEND_URL = get_backend_url()
if not BACKEND_URL:
    print("ERROR: Could not find REACT_APP_BACKEND_URL in frontend/.env")
    sys.exit(1)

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
    try:
        print(f"Testing root endpoint: {API_URL}/")
        response = requests.get(f"{API_URL}/")
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text}")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "KrishiMitra" in data["message"]
        print("✅ Root endpoint test passed")
        return True
    except Exception as e:
        print(f"❌ Root endpoint test failed: {str(e)}")
        return False

# Test Google Gemini Integration Setup with Gemini 1.5 Flash
def test_gemini_integration():
    try:
        print(f"Testing Gemini 1.5 Flash integration via text analysis")
        response = requests.post(
            f"{API_URL}/analyze-text",
            json={
                "text": "Test message for Gemini 1.5 Flash integration",
                "crop_type": "wheat",
                "language": "english"
            }
        )
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")  # Print first 200 chars
        assert response.status_code == 200
        data = response.json()
        assert "analysis" in data
        assert len(data["analysis"]) > 0
        print("✅ Google Gemini 1.5 Flash Integration test passed")
        return True
    except Exception as e:
        print(f"❌ Google Gemini 1.5 Flash Integration test failed: {str(e)}")
        return False

# Test Text Analysis API - English
def test_text_analysis_english():
    try:
        print("Testing Text Analysis API with English input")
        response = requests.post(
            f"{API_URL}/analyze-text",
            json={
                "text": "My wheat crop has yellow leaves and some black spots",
                "crop_type": "wheat",
                "language": "english",
                "location": "Delhi"
            }
        )
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert "analysis" in data
        assert "sentiment" in data
        assert "problem_id" in data
        assert len(data["analysis"]) > 0
        print("✅ Text Analysis API (English) test passed")
        return True
    except Exception as e:
        print(f"❌ Text Analysis API (English) test failed: {str(e)}")
        return False

# Test Text Analysis API - Hindi
def test_text_analysis_hindi():
    try:
        print("Testing Text Analysis API with Hindi input")
        response = requests.post(
            f"{API_URL}/analyze-text",
            json={
                "text": "मेरे गेहूं के पौधों के पत्ते पीले हो रहे हैं",  # My wheat plant leaves are turning yellow
                "crop_type": "wheat",
                "language": "hindi",
                "location": "Punjab"
            }
        )
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert "analysis" in data
        assert "sentiment" in data
        assert "problem_id" in data
        assert len(data["analysis"]) > 0
        print("✅ Text Analysis API (Hindi) test passed")
        return True
    except Exception as e:
        print(f"❌ Text Analysis API (Hindi) test failed: {str(e)}")
        return False

# Test Image Analysis API
def test_image_analysis():
    try:
        print("Testing Image Analysis API with base64 image")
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
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert "analysis" in data
        assert "problem_id" in data
        assert len(data["analysis"]) > 0
        print("✅ Image Analysis API test passed")
        return True
    except Exception as e:
        print(f"❌ Image Analysis API test failed: {str(e)}")
        return False

# Test Voice Analysis API
def test_voice_analysis():
    try:
        print("Testing Voice Analysis API with transcribed text")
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
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert "analysis" in data
        assert "sentiment" in data
        assert "problem_id" in data
        assert len(data["analysis"]) > 0
        print("✅ Voice Analysis API test passed")
        return True
    except Exception as e:
        print(f"❌ Voice Analysis API test failed: {str(e)}")
        return False

# Test Location Recommendations API
def test_location_recommendations():
    try:
        print("Testing Location Recommendations API with GPS coordinates")
        response = requests.post(
            f"{API_URL}/location-recommendations",
            json={
                "latitude": 28.6139,  # Delhi coordinates
                "longitude": 77.2090,
                "crop_type": "wheat"
            }
        )
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert "location" in data
        assert len(data["recommendations"]) > 0
        print("✅ Location Recommendations API test passed")
        return True
    except Exception as e:
        print(f"❌ Location Recommendations API test failed: {str(e)}")
        return False

# Test Chat API - Single message
def test_chat_single_message():
    try:
        print("Testing Chat API with single message")
        session_id = str(uuid.uuid4())
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "session_id": session_id,
                "message": "What are the best practices for growing wheat?",
                "language": "english"
            }
        )
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "session_id" in data
        assert data["session_id"] == session_id
        assert len(data["response"]) > 0
        print("✅ Chat API (Single Message) test passed")
        return session_id, True
    except Exception as e:
        print(f"❌ Chat API (Single Message) test failed: {str(e)}")
        return None, False

# Test Chat API - Conversation (multiple messages)
def test_chat_conversation():
    try:
        print("Testing Chat API with multi-turn conversation")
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
        print(f"Status code: {response2.status_code}")
        print(f"Response: {response2.text[:200]}...")
        assert response2.status_code == 200
        data = response2.json()
        assert "response" in data
        assert len(data["response"]) > 0
        print("✅ Chat API (Conversation) test passed")
        return session_id, True
    except Exception as e:
        print(f"❌ Chat API (Conversation) test failed: {str(e)}")
        return None, False

# Test Chat History API
def test_chat_history(session_id=None):
    try:
        print("Testing Chat History API")
        # Create a session with messages if not provided
        if not session_id:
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
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0  # Should have at least one message
        print("✅ Chat History API test passed")
        return True
    except Exception as e:
        print(f"❌ Chat History API test failed: {str(e)}")
        return False

# Test Problems API (Database Operations)
def test_problems_api():
    try:
        print("Testing Problems API (Database Operations)")
        response = requests.get(f"{API_URL}/problems")
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # We should have at least the problems we created in previous tests
        assert len(data) > 0
        print("✅ Problems API (Database Operations) test passed")
        return True
    except Exception as e:
        print(f"❌ Problems API (Database Operations) test failed: {str(e)}")
        return False

# Run all tests
if __name__ == "__main__":
    print("Starting KrishiMitra Backend API Tests with Gemini 1.5 Flash model...")
    
    # Dictionary to track test results
    test_results = {}
    
    # Test root endpoint
    test_results["Root Endpoint"] = test_root_endpoint()
    time.sleep(1)  # Add a small delay between tests
    
    # Test Gemini integration
    test_results["Gemini 1.5 Flash Integration"] = test_gemini_integration()
    time.sleep(1)
    
    # Test text analysis (English)
    test_results["Text Analysis API (English)"] = test_text_analysis_english()
    time.sleep(1)
    
    # Test text analysis (Hindi)
    test_results["Text Analysis API (Hindi)"] = test_text_analysis_hindi()
    time.sleep(1)
    
    # Test image analysis
    test_results["Image Analysis API"] = test_image_analysis()
    time.sleep(1)
    
    # Test voice analysis
    test_results["Voice Analysis API"] = test_voice_analysis()
    time.sleep(1)
    
    # Test location recommendations
    test_results["Location Recommendations API"] = test_location_recommendations()
    time.sleep(1)
    
    # Test chat (single message)
    session_id, test_results["Chat API (Single Message)"] = test_chat_single_message()
    time.sleep(1)
    
    # Test chat (conversation)
    conv_session_id, test_results["Chat API (Conversation)"] = test_chat_conversation()
    time.sleep(1)
    
    # Test chat history
    if session_id:
        test_results["Chat History API"] = test_chat_history(session_id)
    else:
        test_results["Chat History API"] = test_chat_history()
    time.sleep(1)
    
    # Test problems API
    test_results["Database Operations"] = test_problems_api()
    
    # Print summary
    print("\n=== TEST RESULTS SUMMARY ===")
    all_passed = True
    for test_name, result in test_results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        if not result:
            all_passed = False
        print(f"{test_name}: {status}")
    
    if all_passed:
        print("\n🎉 All tests passed successfully! The KrishiMitra backend with Gemini 1.5 Flash model is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the logs for details.")