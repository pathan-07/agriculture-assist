from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import base64
import io
from PIL import Image
import tempfile
import asyncio
from emergentintegrations.llm.chat import LlmChat, UserMessage, FileContentWithMimeType

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic Models
class CropProblem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    farmer_name: str
    crop_type: str
    problem_description: str
    language: str = "english"
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    image_data: Optional[str] = None
    voice_data: Optional[str] = None
    analysis_result: Optional[str] = None
    recommendations: Optional[str] = None
    sentiment: Optional[str] = None
    urgency_level: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CropProblemCreate(BaseModel):
    farmer_name: str
    crop_type: str
    problem_description: str
    language: str = "english"
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class TextAnalysisRequest(BaseModel):
    text: str
    crop_type: str
    language: str = "english"
    location: Optional[str] = None

class ImageAnalysisRequest(BaseModel):
    image_data: str
    crop_type: str
    location: Optional[str] = None

class VoiceAnalysisRequest(BaseModel):
    voice_text: str
    crop_type: str
    language: str = "english"
    location: Optional[str] = None

class LocationRequest(BaseModel):
    latitude: float
    longitude: float
    crop_type: str

class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    message: str
    response: str
    language: str = "english"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatRequest(BaseModel):
    session_id: str
    message: str
    language: str = "english"

# Helper function to get Gemini API key
def get_gemini_key():
    return os.environ.get('GEMINI_API_KEY', 'AIzaSyArNhTmbJyB4uwo3n23_EAYO9JjyKGwdaI')

# AI Analysis Functions
async def analyze_text_problem(text: str, crop_type: str, language: str = "english", location: str = None):
    """Analyze crop problem using Gemini AI"""
    try:
        chat = LlmChat(
            api_key=get_gemini_key(),
            session_id=f"text-analysis-{uuid.uuid4()}",
            system_message=f"You are KrishiMitra, an expert AI agricultural advisor. Analyze crop problems and provide practical solutions for farmers. Always respond in {language} if requested. Consider location: {location or 'general'}"
        ).with_model("gemini", "gemini-1.5-flash")
        
        user_message = UserMessage(
            text=f"Crop: {crop_type}\nLocation: {location or 'Not specified'}\nProblem: {text}\n\nPlease provide:\n1. Problem classification (disease/pest/nutrient/water/environmental)\n2. Severity assessment\n3. Detailed treatment recommendations\n4. Prevention measures\n5. Estimated timeline for recovery"
        )
        
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"Error in text analysis: {str(e)}")
        return "Unable to analyze the problem. Please try again."

async def analyze_crop_image(image_data: str, crop_type: str, location: str = None):
    """Analyze crop image for disease detection"""
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1] if ',' in image_data else image_data)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
            temp_file.write(image_bytes)
            temp_file_path = temp_file.name
        
        chat = LlmChat(
            api_key=get_gemini_key(),
            session_id=f"image-analysis-{uuid.uuid4()}",
            system_message=f"You are an expert plant pathologist AI. Analyze crop images for diseases, pests, and health issues. Provide detailed diagnosis and treatment recommendations. Consider location: {location or 'general'}"
        ).with_model("gemini", "gemini-2.0-flash")
        
        crop_image = FileContentWithMimeType(
            file_path=temp_file_path,
            mime_type="image/jpeg"
        )
        
        user_message = UserMessage(
            text=f"Analyze this {crop_type} image for:\n1. Disease identification\n2. Pest detection\n3. Nutrient deficiency signs\n4. Overall plant health\n5. Severity assessment\n6. Treatment recommendations\n7. Prevention measures\n\nLocation: {location or 'Not specified'}",
            file_contents=[crop_image]
        )
        
        response = await chat.send_message(user_message)
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
        return response
    except Exception as e:
        logger.error(f"Error in image analysis: {str(e)}")
        return "Unable to analyze the image. Please try again."

async def analyze_sentiment(text: str, language: str = "english"):
    """Analyze sentiment and urgency of farmer's message"""
    try:
        chat = LlmChat(
            api_key=get_gemini_key(),
            session_id=f"sentiment-{uuid.uuid4()}",
            system_message="You are a sentiment analysis expert for agricultural feedback. Analyze farmer messages for sentiment and urgency."
        ).with_model("gemini", "gemini-2.0-flash")
        
        user_message = UserMessage(
            text=f"Analyze the sentiment and urgency of this farmer message (language: {language}): {text}\n\nProvide:\n1. Sentiment: positive/negative/neutral\n2. Urgency level: low/medium/high/critical\n3. Emotional indicators\n4. Recommended response approach"
        )
        
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"Error in sentiment analysis: {str(e)}")
        return "neutral,low,Unable to analyze sentiment"

async def translate_text(text: str, from_lang: str, to_lang: str):
    """Translate text using Gemini"""
    try:
        chat = LlmChat(
            api_key=get_gemini_key(),
            session_id=f"translation-{uuid.uuid4()}",
            system_message=f"You are a professional translator specializing in agricultural terminology. Translate from {from_lang} to {to_lang}."
        ).with_model("gemini", "gemini-2.0-flash")
        
        user_message = UserMessage(
            text=f"Translate this agricultural text from {from_lang} to {to_lang}: {text}"
        )
        
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"Error in translation: {str(e)}")
        return text

async def get_location_recommendations(latitude: float, longitude: float, crop_type: str):
    """Get location-specific agricultural recommendations"""
    try:
        chat = LlmChat(
            api_key=get_gemini_key(),
            session_id=f"location-{uuid.uuid4()}",
            system_message=f"You are a location-specific agricultural advisor. Provide recommendations based on geographic location and local conditions."
        ).with_model("gemini", "gemini-2.0-flash")
        
        user_message = UserMessage(
            text=f"Location: Latitude {latitude}, Longitude {longitude}\nCrop: {crop_type}\n\nProvide location-specific recommendations for:\n1. Best planting times\n2. Common local diseases and pests\n3. Suitable varieties for this region\n4. Local weather considerations\n5. Nearby market information (if available)\n6. Seasonal farming advice"
        )
        
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"Error in location analysis: {str(e)}")
        return "Unable to provide location-specific recommendations."

# API Routes
@api_router.get("/")
async def root():
    return {"message": "KrishiMitra AI Agriculture Advisory System"}

@api_router.post("/analyze-text")
async def analyze_text(request: TextAnalysisRequest):
    """Analyze text-based crop problem"""
    try:
        # Translate if needed
        problem_text = request.text
        if request.language.lower() == "hindi":
            problem_text = await translate_text(request.text, "hindi", "english")
        
        # Analyze the problem
        analysis = await analyze_text_problem(
            problem_text, 
            request.crop_type, 
            request.language,
            request.location
        )
        
        # Analyze sentiment
        sentiment = await analyze_sentiment(request.text, request.language)
        
        # Save to database
        crop_problem = CropProblem(
            farmer_name="Anonymous",
            crop_type=request.crop_type,
            problem_description=request.text,
            language=request.language,
            location=request.location,
            analysis_result=analysis,
            sentiment=sentiment
        )
        
        await db.crop_problems.insert_one(crop_problem.dict())
        
        return {
            "analysis": analysis,
            "sentiment": sentiment,
            "problem_id": crop_problem.id
        }
    except Exception as e:
        logger.error(f"Error in text analysis: {str(e)}")
        raise HTTPException(status_code=500, detail="Analysis failed")

@api_router.post("/analyze-image")
async def analyze_image(request: ImageAnalysisRequest):
    """Analyze crop image for disease detection"""
    try:
        analysis = await analyze_crop_image(
            request.image_data,
            request.crop_type,
            request.location
        )
        
        # Save to database
        crop_problem = CropProblem(
            farmer_name="Anonymous",
            crop_type=request.crop_type,
            problem_description="Image-based analysis",
            location=request.location,
            image_data=request.image_data,
            analysis_result=analysis
        )
        
        await db.crop_problems.insert_one(crop_problem.dict())
        
        return {
            "analysis": analysis,
            "problem_id": crop_problem.id
        }
    except Exception as e:
        logger.error(f"Error in image analysis: {str(e)}")
        raise HTTPException(status_code=500, detail="Image analysis failed")

@api_router.post("/analyze-voice")
async def analyze_voice(request: VoiceAnalysisRequest):
    """Analyze voice input (transcribed text)"""
    try:
        # Translate if needed
        problem_text = request.voice_text
        if request.language.lower() == "hindi":
            problem_text = await translate_text(request.voice_text, "hindi", "english")
        
        # Analyze the problem
        analysis = await analyze_text_problem(
            problem_text,
            request.crop_type,
            request.language,
            request.location
        )
        
        # Analyze sentiment
        sentiment = await analyze_sentiment(request.voice_text, request.language)
        
        # Save to database
        crop_problem = CropProblem(
            farmer_name="Anonymous",
            crop_type=request.crop_type,
            problem_description=request.voice_text,
            language=request.language,
            location=request.location,
            voice_data=request.voice_text,
            analysis_result=analysis,
            sentiment=sentiment
        )
        
        await db.crop_problems.insert_one(crop_problem.dict())
        
        return {
            "analysis": analysis,
            "sentiment": sentiment,
            "problem_id": crop_problem.id
        }
    except Exception as e:
        logger.error(f"Error in voice analysis: {str(e)}")
        raise HTTPException(status_code=500, detail="Voice analysis failed")

@api_router.post("/location-recommendations")
async def location_recommendations(request: LocationRequest):
    """Get location-specific recommendations"""
    try:
        recommendations = await get_location_recommendations(
            request.latitude,
            request.longitude,
            request.crop_type
        )
        
        return {
            "recommendations": recommendations,
            "location": f"Lat: {request.latitude}, Long: {request.longitude}"
        }
    except Exception as e:
        logger.error(f"Error in location recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail="Location analysis failed")

@api_router.post("/chat")
async def chat_with_krishimitra(request: ChatRequest):
    """Chat with KrishiMitra AI"""
    try:
        chat = LlmChat(
            api_key=get_gemini_key(),
            session_id=request.session_id,
            system_message=f"You are KrishiMitra, a friendly AI agricultural advisor. Help farmers with their questions in {request.language}. Be supportive, practical, and provide actionable advice."
        ).with_model("gemini", "gemini-2.0-flash")
        
        user_message = UserMessage(text=request.message)
        response = await chat.send_message(user_message)
        
        # Save chat to database
        chat_message = ChatMessage(
            session_id=request.session_id,
            message=request.message,
            response=response,
            language=request.language
        )
        
        await db.chat_messages.insert_one(chat_message.dict())
        
        return {
            "response": response,
            "session_id": request.session_id
        }
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        raise HTTPException(status_code=500, detail="Chat failed")

@api_router.get("/problems")
async def get_crop_problems():
    """Get all crop problems"""
    try:
        problems = await db.crop_problems.find().sort("timestamp", -1).to_list(100)
        return [CropProblem(**problem) for problem in problems]
    except Exception as e:
        logger.error(f"Error fetching problems: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch problems")

@api_router.get("/chat-history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    try:
        messages = await db.chat_messages.find({"session_id": session_id}).sort("timestamp", 1).to_list(100)
        return [ChatMessage(**message) for message in messages]
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch chat history")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()