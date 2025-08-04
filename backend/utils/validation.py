from typing import Optional, List, Tuple
import re
from datetime import datetime, time, timedelta
import pytz
from phonenumbers import parse as parse_phone, is_valid_number, NumberParseException

class ValidationManager:
    @staticmethod
    def validate_phone_number(phone_number: str) -> Tuple[bool, Optional[str]]:
        """Validate phone number format and check if it's a valid number"""
        try:
            parsed_number = parse_phone(phone_number)
            if not is_valid_number(parsed_number):
                return False, "Invalid phone number format"
            return True, None
        except NumberParseException:
            return False, "Failed to parse phone number"

    @staticmethod
    def validate_script(script: str) -> Tuple[bool, Optional[str]]:
        """Validate call script content for appropriate length and content"""
        if not script or len(script.strip()) < 10:
            return False, "Script is too short (minimum 10 characters)"
        
        if len(script) > 2000:
            return False, "Script is too long (maximum 2000 characters)"
        
        # Check for required disclosure statements
        required_disclosures = [
            "automated call",
            "AI-generated voice",
            "opt out"
        ]
        
        missing_disclosures = []
        for disclosure in required_disclosures:
            if disclosure.lower() not in script.lower():
                missing_disclosures.append(disclosure)
        
        if missing_disclosures:
            return False, f"Missing required disclosures: {', '.join(missing_disclosures)}"
        
        return True, None

    @staticmethod
    def validate_calling_time(phone_number: str, customer_timezone: Optional[str] = None) -> Tuple[bool, Optional[str]]:
        """Validate if it's an appropriate time to call based on TCPA regulations"""
        try:
            # Default to EST if timezone not provided
            if not customer_timezone:
                customer_timezone = 'America/New_York'

            # Get timezone object
            tz = pytz.timezone(customer_timezone)
            
            # Get current time in customer's timezone
            current_time = datetime.now(pytz.UTC).astimezone(tz).time()
            
            # TCPA restrictions: calls allowed between 8 AM and 9 PM in recipient's timezone
            allowed_start = time(8, 0)  # 8 AM
            allowed_end = time(21, 0)   # 9 PM
            
            if allowed_start <= current_time <= allowed_end:
                return True, None
            else:
                return False, f"Outside allowed calling hours (8 AM - 9 PM) in {customer_timezone}"
                
        except pytz.exceptions.UnknownTimeZoneError:
            return False, f"Invalid timezone: {customer_timezone}"
        except Exception as e:
            return False, f"Error validating calling time: {str(e)}"

    @staticmethod
    def validate_dnc_status(phone_number: str) -> Tuple[bool, Optional[str]]:
        """Check if phone number is on Do Not Call list"""
        try:
            # TODO: Implement actual DNC list checking
            # This is a placeholder - in production, integrate with actual DNC registry
            # Example implementation:
            # 1. Check internal DNC list
            # 2. Check national DNC registry
            # 3. Check state-specific DNC lists
            
            # For now, we'll assume the number is not on DNC list
            return True, None
            
        except Exception as e:
            return False, f"Error checking DNC status: {str(e)}"

    @staticmethod
    def validate_consent_requirements(customer_data: dict) -> Tuple[bool, Optional[str]]:
        """Validate customer consent status and requirements"""
        if not customer_data.get('consent_given'):
            return False, "Customer has not provided consent for automated calls"
            
        # Check consent expiration if applicable
        consent_date = customer_data.get('consent_date')
        if consent_date:
            consent_expiry = datetime.fromisoformat(consent_date) + timedelta(days=365)
            if datetime.now() > consent_expiry:
                return False, "Customer consent has expired"
                
        return True, None

    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitize input text to prevent injection attacks"""
        # Remove any potential script tags
        text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL)
        
        # Remove any HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove any potential SQL injection patterns
        text = re.sub(r'[\\\"\\'\;\-\-]', '', text)
        
        return text.strip()

    @staticmethod
    def validate_analytics_request(start_date: datetime, end_date: datetime) -> Tuple[bool, Optional[str]]:
        """Validate analytics date range request"""
        if start_date > end_date:
            return False, "Start date must be before end date"
            
        if end_date > datetime.now():
            return False, "End date cannot be in the future"
            
        # Limit query range to prevent performance issues
        max_days = 90
        date_diff = (end_date - start_date).days
        if date_diff > max_days:
            return False, f"Date range cannot exceed {max_days} days"
            
        return True, None