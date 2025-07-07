import requests
import json
import base64
import os
import uuid
from PIL import Image
import io
import time

# Use local backend URL for testing
API_URL = "http://localhost:8001/api"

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

# Test Google Gemini Integration Setup
def test_gemini_integration():
    try:
        print(f"Testing Gemini integration via text analysis")
        response = requests.post(
            f"{API_URL}/analyze-text",
            json={
                "text": "Test message for Gemini integration",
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
        print("✅ Google Gemini Integration test passed")
        return True
    except Exception as e:
        print(f"❌ Google Gemini Integration test failed: {str(e)}")
        return False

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
    
    # Dictionary to track test results
    test_results = {}
    
    # Test root endpoint
    test_results["Root Endpoint"] = test_root_endpoint()
    time.sleep(1)  # Add a small delay between tests
    
    # Test Gemini integration
    test_results["Gemini Integration"] = test_gemini_integration()
    time.sleep(1)
    
    # Test text analysis (English)
    test_results["Text Analysis (English)"] = test_text_analysis_english()
    time.sleep(1)
    
    # Test text analysis (Hindi)
    test_results["Text Analysis (Hindi)"] = test_text_analysis_hindi()
    time.sleep(1)
    
    # Test image analysis
    test_results["Image Analysis"] = test_image_analysis()
    time.sleep(1)
    
    # Test voice analysis
    test_results["Voice Analysis"] = test_voice_analysis()
    time.sleep(1)
    
    # Test location recommendations
    test_results["Location Recommendations"] = test_location_recommendations()
    time.sleep(1)
    
    # Test chat (single message)
    session_id, test_results["Chat (Single Message)"] = test_chat_single_message()
    time.sleep(1)
    
    # Test chat (conversation)
    conv_session_id, test_results["Chat (Conversation)"] = test_chat_conversation()
    time.sleep(1)
    
    # Test chat history
    if session_id:
        test_results["Chat History"] = test_chat_history(session_id)
    else:
        test_results["Chat History"] = test_chat_history()
    time.sleep(1)
    
    # Test problems API
    test_results["Problems API"] = test_problems_api()
    
    # Print summary
    print("\n=== TEST RESULTS SUMMARY ===")
    all_passed = True
    for test_name, result in test_results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        if not result:
            all_passed = False
        print(f"{test_name}: {status}")
    
    if all_passed:
        print("\n🎉 All tests passed successfully! The KrishiMitra backend is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the logs for details.")