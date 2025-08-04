from fastapi import APIRouter, HTTPException, BackgroundTasks
from models import CallInitiate, CallLog
from utils.firebase import FirebaseManager
from utils.validation import ValidationManager
from utils.audio import AudioManager
from config import settings
from typing import List
from datetime import datetime
import asyncio
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

router = APIRouter()
twilio_client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

async def process_call(customer_id: str, script: str, voice_type: str):
    """Process call in background"""
    try:
        # Get customer data
        customer = await FirebaseManager.get_customer(customer_id)
        if not customer:
            raise ValueError("Customer not found")

        # Validate calling time and DNC status
        if not ValidationManager.validate_calling_time(customer['phone_number']):
            raise ValueError("Outside permitted calling hours")
        
        if not ValidationManager.validate_dnc_status(customer['phone_number']):
            raise ValueError("Phone number is on DNC list")

        # Generate audio
        audio_content = await AudioManager.generate_audio(script, voice_type)
        if not audio_content:
            raise ValueError("Failed to generate audio")

        # Save audio to temporary file
        audio_file_path = await AudioManager.save_audio_temp(audio_content)
        if not audio_file_path:
            raise ValueError("Failed to save audio file")

        try:
            # Upload to Firebase Storage
            audio_url = await FirebaseManager.upload_audio_file(
                audio_content,
                f"calls/{customer_id}/{datetime.utcnow().isoformat()}.mp3"
            )

            # Initiate Twilio call
            call = twilio_client.calls.create(
                to=customer['phone_number'],
                from_=settings.TWILIO_PHONE_NUMBER,
                url=audio_url,
                status_callback=f"{settings.API_BASE_URL}/api/v1/calls/callback",
                status_callback_event=['completed'],
                record=True
            )

            # Create call log
            call_data = {
                'customer_id': customer_id,
                'call_timestamp': datetime.utcnow(),
                'duration': 0,  # Will be updated in callback
                'outcome': 'initiated',
                'script_used': script,
                'recording_url': None,  # Will be updated in callback
                'conversation_log': {
                    'call_sid': call.sid,
                    'voice_type': voice_type
                }
            }
            
            await FirebaseManager.create_call_log(call_data)

        finally:
            # Cleanup temporary file
            await AudioManager.cleanup_temp_file(audio_file_path)

    except Exception as e:
        # Log error and update call status if needed
        print(f"Error processing call: {str(e)}")
        call_data = {
            'customer_id': customer_id,
            'call_timestamp': datetime.utcnow(),
            'duration': 0,
            'outcome': 'error',
            'script_used': script,
            'recording_url': None,
            'conversation_log': {'error': str(e)}
        }
        await FirebaseManager.create_call_log(call_data)

@router.post("/initiate", response_model=dict)
async def initiate_call(call_data: CallInitiate, background_tasks: BackgroundTasks):
    """Initiate a new call"""
    # Validate customer existence
    customer = await FirebaseManager.get_customer(call_data.customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Validate script
    script_valid, script_error = ValidationManager.validate_script(call_data.script)
    if not script_valid:
        raise HTTPException(status_code=400, detail=script_error)

    # Validate consent
    consent_valid, consent_error = ValidationManager.validate_consent_requirements(customer)
    if not consent_valid:
        raise HTTPException(status_code=400, detail=consent_error)

    # Add call processing to background tasks
    background_tasks.add_task(
        process_call,
        call_data.customer_id,
        call_data.script,
        call_data.voice_type
    )

    return {"message": "Call initiated", "status": "processing"}

@router.post("/callback")
async def call_callback(call_sid: str, call_status: str, call_duration: int = 0, recording_url: str = None):
    """Handle Twilio call status callback"""
    try:
        # Get call log by call SID
        call_logs = await FirebaseManager.get_call_logs()
        call_log = next(
            (log for log in call_logs if log['conversation_log'].get('call_sid') == call_sid),
            None
        )

        if call_log:
            # Update call log with final status
            update_data = {
                'outcome': call_status,
                'duration': call_duration,
                'recording_url': recording_url
            }
            await FirebaseManager.update_call_log(call_log['id'], update_data)

        return {"message": "Callback processed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs/{customer_id}", response_model=List[CallLog])
async def get_customer_call_logs(customer_id: str):
    """Get call logs for a specific customer"""
    try:
        logs = await FirebaseManager.get_call_logs(customer_id=customer_id)
        return [CallLog(**log) for log in logs]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))