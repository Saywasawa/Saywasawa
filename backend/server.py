from fastapi import FastAPI, APIRouter, HTTPException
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
from emergentintegrations.llm.chat import LlmChat, UserMessage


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


# Define Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

class SongRequest(BaseModel):
    theme: Optional[str] = "Having A Mustard Seed-size Faith"
    style: Optional[str] = "Contemporary Worship"

class Song(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    lyrics: str
    theme: str
    style: str
    verse_reference: str = "Luke 17:5-6"
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

@api_router.post("/generate-song", response_model=Song)
async def generate_song(request: SongRequest):
    """Generate a song based on Luke 17:5-6 about having mustard seed faith"""
    try:
        # Get the API key from environment
        api_key = os.environ.get('EMERGENT_LLM_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="API key not configured")
        
        # Create the LLM chat instance
        chat = LlmChat(
            api_key=api_key,
            session_id=str(uuid.uuid4()),
            system_message="""You are a creative worship songwriter. Create original, heartfelt songs 
            based on biblical themes. Your songs should be meaningful, poetic, and easy to sing. 
            Structure your songs with clear verses and chorus. Make them inspiring and faith-building."""
        ).with_model("openai", "gpt-4o-mini")
        
        # Create the prompt for song generation
        prompt = f"""Create a beautiful song about "{request.theme}" based on Luke 17:5-6, which says:
        "The apostles said to the Lord, 'Increase our faith!' He replied, 'If you have faith as small as a mustard seed, 
        you can say to this mulberry tree, "Be uprooted and planted in the sea," and it will obey you.'"
        
        Style: {request.style}
        
        Please create:
        1. A compelling song title
        2. Verse 1
        3. Chorus (that can be repeated)
        4. Verse 2
        5. Chorus (repeat)
        6. Bridge
        7. Final Chorus
        
        Format your response EXACTLY like this:
        TITLE: [Song Title]
        
        VERSE 1:
        [Verse 1 lyrics]
        
        CHORUS:
        [Chorus lyrics]
        
        VERSE 2:
        [Verse 2 lyrics]
        
        CHORUS:
        [Chorus lyrics - repeat same as above]
        
        BRIDGE:
        [Bridge lyrics]
        
        CHORUS:
        [Final chorus - repeat same as above]
        """
        
        # Send message to LLM
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        # Parse the response to extract title
        lines = response.strip().split('\n')
        title = "Faith Like a Mustard Seed"
        for line in lines:
            if line.startswith("TITLE:"):
                title = line.replace("TITLE:", "").strip()
                break
        
        # Create song object
        song = Song(
            title=title,
            lyrics=response,
            theme=request.theme,
            style=request.style
        )
        
        # Save to database
        await db.songs.insert_one(song.dict())
        
        return song
        
    except Exception as e:
        logger.error(f"Error generating song: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate song: {str(e)}")

@api_router.get("/songs", response_model=List[Song])
async def get_songs():
    """Get all generated songs"""
    songs = await db.songs.find().sort("created_at", -1).to_list(100)
    return [Song(**song) for song in songs]

@api_router.get("/songs/{song_id}", response_model=Song)
async def get_song(song_id: str):
    """Get a specific song by ID"""
    song = await db.songs.find_one({"id": song_id})
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    return Song(**song)

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
