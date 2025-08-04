# Voice Clone Calling System Frontend

This is the frontend application for the Voice Clone Calling System, built with Next.js 14, TypeScript, and Tailwind CSS. It provides a modern, responsive interface for managing customers, handling voice-cloned calls, and viewing analytics.

## Features

- User Authentication with Firebase
- Customer Management Dashboard
- Voice-Cloned Call Initiation
- Call History and Logs
- Real-time Analytics and Reporting
- Responsive Design with Tailwind CSS

## Prerequisites

- Node.js 18.x or higher
- npm or yarn
- Firebase Project

## Environment Setup

1. Create a `.env.local` file in the root directory with the following variables:

```env
# Firebase Configuration
NEXT_PUBLIC_FIREBASE_API_KEY=your_api_key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_auth_domain
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=your_storage_bucket
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=your_messaging_sender_id
NEXT_PUBLIC_FIREBASE_APP_ID=your_app_id

# API Configuration
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

2. Install dependencies:

```bash
npm install
# or
yarn install
```

## Development

Run the development server:

```bash
npm run dev
# or
yarn dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

## Project Structure

```
src/
├── app/                    # Next.js 14 app directory
│   ├── dashboard/         # Dashboard pages
│   │   ├── analytics/    # Analytics page
│   │   ├── calls/       # Calls management
│   │   └── customers/   # Customer management
│   ├── login/           # Authentication page
│   └── layout.tsx       # Root layout
├── components/           # Reusable components
├── config/              # Configuration files
├── contexts/            # React contexts
├── lib/                 # Utilities and API
└── types/               # TypeScript types
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build production application
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript compiler check

## Deployment

1. Build the application:
```bash
npm run build
```

2. Deploy to Vercel:
```bash
vercel
```

## Features

### Authentication
- Email/Password login with Firebase
- Protected routes and authentication state management

### Customer Management
- Add, edit, and delete customers
- Search and filter customers
- View customer details and call history

### Call Management
- Initiate voice-cloned calls
- Choose between ElevenLabs and Google TTS voices
- View call logs and recordings
- Monitor call status and outcomes

### Analytics
- Real-time call metrics
- Customer engagement analytics
- Interactive charts and graphs
- Date range filtering

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.