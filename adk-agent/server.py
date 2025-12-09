import os
import io
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from production_agent.agent import AgriAgent

# Initialize Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AgriServer")

app = FastAPI(title="Agri-Friend Agent API", version="1.0.0")

# Initialize Agent
agent = AgriAgent()

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    response: str

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Text-based chat endpoint.
    """
    try:
        response_text = agent.generate_response(request.query)
        return ChatResponse(response=response_text)
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/voice")
async def voice_endpoint(file: UploadFile = File(...)):
    """
    Voice-based endpoint. 
    Accepts an audio file, transcribes it, thinks, and returns audio.
    """
    try:
        # Read audio file
        audio_content = await file.read()
        
        # 1. Transcribe
        logger.info("Transcribing audio...")
        user_text = agent.transcribe_audio(audio_content)
        logger.info(f"User said: {user_text}")
        
        if not user_text:
            return JSONResponse(content={"error": "Could not recognize speech"}, status_code=400)

        # 2. Generate Answer
        logger.info("Generating response...")
        response_text = agent.generate_response(user_text)
        logger.info(f"Agent reply: {response_text}")

        # 3. Synthesize Speech
        logger.info("Synthesizing speech...")
        audio_output = agent.synthesize_speech(response_text)

        # Return audio
        return Response(content=audio_output, media_type="audio/mpeg")

    except Exception as e:
        logger.error(f"Voice error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8080)))