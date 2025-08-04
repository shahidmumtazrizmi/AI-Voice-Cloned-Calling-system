import requests
from google.cloud import texttospeech
from config import settings
from typing import Optional
import tempfile
import os

class AudioManager:
    @staticmethod
    async def generate_elevenlabs_audio(text: str) -> Optional[bytes]:
        """Generate audio using ElevenLabs voice cloning API"""
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{settings.ELEVENLABS_VOICE_ID}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": settings.ELEVENLABS_API_KEY
        }
        
        data = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        try:
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            return response.content
        except requests.exceptions.RequestException as e:
            print(f"ElevenLabs API error: {e}")
            return None

    @staticmethod
    async def generate_google_tts_audio(text: str) -> Optional[bytes]:
        """Generate audio using Google Cloud Text-to-Speech as fallback"""
        try:
            client = texttospeech.TextToSpeechClient()
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                name="en-US-Wavenet-C",
                ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
            )
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=0.9,
                pitch=0
            )
            
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            return response.audio_content
        except Exception as e:
            print(f"Google TTS error: {e}")
            return None

    @staticmethod
    async def save_audio_temp(audio_content: bytes) -> Optional[str]:
        """Save audio content to a temporary file"""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
                temp_file.write(audio_content)
                return temp_file.name
        except Exception as e:
            print(f"Error saving temporary audio file: {e}")
            return None

    @staticmethod
    async def cleanup_temp_file(file_path: str) -> None:
        """Clean up temporary audio file"""
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
        except Exception as e:
            print(f"Error cleaning up temporary file: {e}")

    @staticmethod
    async def generate_audio(text: str, voice_type: str = "elevenlabs") -> Optional[bytes]:
        """Generate audio using specified voice type with fallback"""
        if voice_type == "elevenlabs":
            audio_content = await AudioManager.generate_elevenlabs_audio(text)
            if audio_content:
                return audio_content
            
            # Fallback to Google TTS if ElevenLabs fails
            print("Falling back to Google TTS...")
            
        return await AudioManager.generate_google_tts_audio(text)