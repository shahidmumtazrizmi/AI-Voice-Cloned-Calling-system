# Voice Clone Calling System Backend

This is the backend service for the Voice Clone Calling System, built with FastAPI and Firebase. It provides APIs for managing customers, handling voice-cloned calls, and generating analytics.

## Features

- Customer Management API
- Automated Voice-Cloned Calling System
- Call Analytics and Reporting
- Integration with ElevenLabs for Voice Cloning
- Integration with Google Cloud TTS as fallback
- Twilio Integration for Call Handling
- Firebase Firestore Database
- Secure Authentication and Authorization

## Prerequisites

- Python 3.10 or higher
- Firebase Account and Project
- Twilio Account
- ElevenLabs API Key
- Google Cloud Project with enabled APIs:
  - Cloud Text-to-Speech
  - Dialogflow
  - Firebase Admin SDK

## Environment Setup

1. Create a `.env` file in the root directory with the following variables:

```env
# Firebase Configuration
FIREBASE_CREDENTIALS=path/to/firebase-credentials.json

# Twilio Configuration
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_twilio_phone_number

# ElevenLabs Configuration
ELEVENLABS_API_KEY=your_api_key
ELEVENLABS_VOICE_ID=your_voice_id

# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_APPLICATION_CREDENTIALS=path/to/google-credentials.json

# Dialogflow Configuration
DIALOGFLOW_PROJECT_ID=your_dialogflow_project_id

# Application Settings
DEBUG=True
API_BASE_URL=http://localhost:8000
```

2. Install dependencies:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Application

1. Start the FastAPI server:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

2. Access the API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Customers
- `POST /api/v1/customers/` - Create a new customer
- `GET /api/v1/customers/` - List all customers
- `GET /api/v1/customers/{customer_id}` - Get customer details
- `PUT /api/v1/customers/{customer_id}` - Update customer
- `DELETE /api/v1/customers/{customer_id}` - Delete customer

### Calls
- `POST /api/v1/calls/initiate` - Initiate a new call
- `POST /api/v1/calls/callback` - Handle Twilio call status callback
- `GET /api/v1/calls/logs/{customer_id}` - Get customer call logs

### Analytics
- `GET /api/v1/analytics/call-metrics` - Get call analytics
- `GET /api/v1/analytics/customer-metrics` - Get customer analytics

## Testing

Run the test suite:

```bash
pytest
```

## Deployment

1. Set up Google Cloud Run:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/voice-clone-system
gcloud run deploy voice-clone-system --image gcr.io/PROJECT_ID/voice-clone-system
```

2. Update environment variables in Google Cloud Run service

3. Configure Twilio webhook URLs to point to your deployed service

## Security Considerations

- All endpoints require authentication
- Input validation for all requests
- Rate limiting on API endpoints
- Secure storage of sensitive information
- CORS configuration for production
- Regular security audits

## Compliance

- TCPA compliance for automated calls
- GDPR compliance for data handling
- Voice cloning consent management
- Do Not Call (DNC) list integration

## Monitoring and Logging

- Application logs stored in `app.log`
- Integration with Google Cloud Logging
- Error tracking and monitoring
- Performance metrics collection

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.