import os
import logging
from typing import Optional
from litellm import completion
from google.cloud import speech
from google.cloud import texttospeech

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgriAgent:
    def __init__(self):
        self.model_name = os.getenv("MODEL_NAME", "gemini-1.5-flash")
        self.project_id = os.getenv("PROJECT_ID")
        
        # System prompt for the persona
        self.system_prompt = (
            "You are Agri-Friend, an expert agricultural advisor designed to help farmers. "
            "Your goal is to provide intelligent, optimal solutions to farming queries. "
            "You are knowledgeable about crop types, soil conditions, pest control, weather patterns, and sustainable farming practices. "
            "Always be polite, encouraging, and practical in your advice. "
            "If asked about something outside of agriculture, gently steer the conversation back to farming."
        )

        # Initialize Google Cloud clients if credentials are available
        try:
            self.speech_client = speech.SpeechClient()
            self.tts_client = texttospeech.TextToSpeechClient()
            logger.info("Google Cloud Audio clients initialized successfully.")
        except Exception as e:
            logger.warning(f"Failed to initialize Google Cloud Audio clients: {e}. Voice features may not work.")
            self.speech_client = None
            self.tts_client = None

    def generate_response(self, user_query: str) -> str:
        """
        Generates a text response using the LLM.
        """
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_query}
            ]
            
            response = completion(
                model=self.model_name,
                messages=messages
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I'm sorry, I'm having trouble thinking right now. Please try again later."

    def transcribe_audio(self, audio_content: bytes) -> str:
        """
        Transcribes audio content to text using Google Cloud Speech-to-Text.
        Assumes linear16 encoding or wav for simplicity, can be expanded.
        """
        if not self.speech_client:
            raise RuntimeError("Speech client not initialized.")

        audio = speech.RecognitionAudio(content=audio_content)
        
        # Configure for typical phone/mic audio
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=44100, # Adjust as necessary or make dynamic
            language_code="en-US", # Can be made dynamic
        )
        
        # For simplicity, we might need to detect config from header if it's a wav file,
        # or use a standard format for the upload.
        # Let's try default recognition which can sometimes handle wav headers automatically if newer models are used
        # or we might need to be specific.
        # SAFEGUARD: If raw bytes are passed, we assume specific config. 
        # Ideally, use an ffmpeg wrapper or pydub to standardize before sending, 
        # but for this starter, we'll assume the client sends valid LINEAR16 or FLAC.
        
        # Better approach for flexibility:
        config = speech.RecognitionConfig(
            language_code="en-US",
            enable_automatic_punctuation=True,
        )

        response = self.speech_client.recognize(config=config, audio=audio)

        if not response.results:
            return ""

        # Just get the first result
        return response.results[0].alternatives[0].transcript

    def synthesize_speech(self, text: str) -> bytes:
        """
        Converts text to audio using Google Cloud Text-to-Speech.
        """
        if not self.tts_client:
            raise RuntimeError("TTS client not initialized.")

        synthesis_input = texttospeech.SynthesisInput(text=text)

        # Build the voice request, select the language code ("en-US") and the ssml
        # voice gender ("NEUTRAL")
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
        )

        # Select the type of audio file you want returned
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )

        response = self.tts_client.synthesize_speech(
            input=synthesis_input, voice=voice, audio_config=audio_config
        )

        return response.audio_content