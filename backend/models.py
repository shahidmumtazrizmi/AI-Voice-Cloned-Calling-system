from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
import phonenumbers

class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    phone_number: str = Field(..., example="+1234567890")
    email: Optional[EmailStr] = None
    lead_status: str = Field(default="prospect", regex="^(prospect|active|inactive)$")
    notes: Optional[str] = Field(default=None, max_length=1000)
    consent_given: bool = Field(default=False)

    @validator('phone_number')
    def validate_phone_number(cls, v):
        try:
            phone_number = phonenumbers.parse(v)
            if not phonenumbers.is_valid_number(phone_number):
                raise ValueError('Invalid phone number')
            return phonenumbers.format_number(phone_number, phonenumbers.PhoneNumberFormat.E164)
        except phonenumbers.NumberParseException:
            raise ValueError('Invalid phone number format')

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(CustomerBase):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone_number: Optional[str] = None

class Customer(CustomerBase):
    id: str
    is_deleted: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class CallLog(BaseModel):
    id: str
    customer_id: str
    call_timestamp: datetime
    duration: int = Field(..., ge=0)  # Duration in seconds
    outcome: str = Field(..., regex="^(initiated|answered|voicemail|disconnected)$")
    script_used: str
    recording_url: Optional[str] = None
    conversation_log: dict

    class Config:
        from_attributes = True

class CallInitiate(BaseModel):
    customer_id: str
    script: str = Field(..., min_length=10, max_length=2000)
    voice_type: str = Field(default="elevenlabs", regex="^(elevenlabs|google)$")

class AnalyticsTimeRange(BaseModel):
    start_date: datetime
    end_date: datetime

class CallAnalytics(BaseModel):
    total_calls: int
    success_rate: float
    average_duration: float
    calls_by_outcome: dict
    daily_trends: List[dict]