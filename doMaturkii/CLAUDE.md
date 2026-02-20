# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# DoMaturkii - Educational Platform for Polish High School Students

This is a comprehensive web application designed to support Polish high school students preparing for their final exams (matura). The platform combines educational content, tutoring services, and motivational resources.

## Architecture

**Full-Stack Application:**
- **Backend:** Django 5.2.6 with Django REST Framework
- **Frontend:** React 18 with TypeScript and Material-UI
- **Database:** MySQL 8.0 (Docker container)
- **Authentication:** JWT-based authentication

## Project Structure

```
doMaturkii/
├── backend/                 # Django backend
│   ├── domaturkii/         # Main Django project
│   ├── accounts/           # User authentication & profiles
│   ├── courses/            # Course management system
│   ├── quizzes/            # Quiz system for courses
│   ├── tutoring/           # Tutoring announcements
│   ├── motivation/         # Motivational content
│   ├── requirements.txt    # Python dependencies
│   └── .env               # Environment variables
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── pages/          # Page components
│   │   ├── contexts/       # React contexts (Auth)
│   │   ├── services/       # API service layer
│   │   ├── types/          # TypeScript interfaces
│   │   └── utils/          # Utility functions
│   ├── package.json        # Node dependencies
│   └── tsconfig.json      # TypeScript configuration
├── docker-compose.yml      # MySQL database setup
└── mysql/                 # Database initialization
```

## Development Commands

### Database Setup
```bash
# Start MySQL database
docker-compose up -d

# Create and apply migrations (from backend/)
cd backend
python manage.py makemigrations
python manage.py migrate

# Create superuser (admin account already configured)
# Default admin: admin@domaturkii.pl / admin
```

### Backend Development
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run development server
python manage.py runserver
# http://localhost:8000/

# Access admin interface
# http://localhost:8000/admin/
# Login: admin@domaturkii.pl / admin
```

### Frontend Development
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
# http://localhost:3000/
```

## Core Features

### User Management
- **3 User Types:** Student, Teacher, Admin
- **Registration:** Students and teachers can register via frontend
- **Authentication:** JWT-based with refresh tokens
- **Profiles:** Extended profiles with type-specific fields
- **Admin Account:** Pre-configured admin@domaturkii.pl / admin

### Educational Modules

1. **Course Management**
   - Teachers upload PDF materials
   - Students browse and enroll in courses
   - Favorites system for students
   - Rating and review system
   - Subject categorization with color coding

2. **Quiz System**
   - Multiple choice, true/false, and open questions
   - Time limits and attempt restrictions
   - Automatic scoring for closed questions
   - Progress tracking
   - Courses end with quizzes

3. **Tutoring Platform**
   - Tutors post announcements with rates and availability
   - Students send tutoring requests
   - Built-in communication system
   - Location-based and online options
   - Review system for tutors

4. **Motivational Content**
   - Daily motivational quotes
   - Success stories from graduates
   - Study tips with difficulty levels
   - Like system for tips
   - Featured content rotation

## API Endpoints

### Authentication (`/api/auth/`)
- `POST /register/` - User registration (student/teacher only)
- `POST /login/` - User login
- `GET /profile/` - Get user profile
- `PUT /profile/update/` - Update profile

### Courses (`/api/courses/`)
- `GET /subjects/` - List subjects
- `GET /` - List courses (with filters)
- `POST /` - Create course (teachers only)
- `POST /{id}/enroll/` - Enroll in course
- `POST /{id}/favorite/` - Toggle favorite
- `GET /my-courses/` - User's enrolled courses
- `GET /my-favorites/` - User's favorite courses

### Quizzes (`/api/quizzes/`)
- `GET /course/{id}/` - Get course quizzes
- `POST /{id}/start/` - Start quiz attempt
- `POST /attempt/{id}/submit/` - Submit quiz answers

### Tutoring (`/api/tutoring/`)
- `GET /` - List tutoring announcements
- `POST /{id}/request/` - Request tutoring
- `GET /my-requests/` - User's requests
- `GET /received-requests/` - Received requests (tutors)

### Motivation (`/api/motivation/`)
- `GET /quotes/random/` - Random motivational quote
- `GET /stories/` - Success stories
- `GET /tips/` - Study tips
- `POST /tips/{id}/like/` - Like/unlike tip
- `GET /daily/` - Daily motivation content

## Database Models

### Key Relationships
- **User** (custom) → StudentProfile/TeacherProfile (1:1)
- **Course** → Subject (M:1), Teacher (M:1)
- **Enrollment** → Student (M:1), Course (M:1)
- **Quiz** → Course (M:1)
- **Question** → Quiz (M:1), Answers (1:M)
- **TutoringAnnouncement** → Tutor (M:1), Subject (M:1)

## Configuration Files

### Backend (.env)
```
DEBUG=True
SECRET_KEY=django-insecure-your-secret-key-here-change-in-production
DB_NAME=domaturkii
DB_USER=app_user
DB_PASSWORD=app_password
DB_HOST=localhost
DB_PORT=3306
```

### Frontend Features
- **Material-UI Theme:** Custom theme with primary blue color
- **Responsive Design:** Mobile-first approach
- **Authentication Context:** Global auth state management
- **Error Handling:** Comprehensive error handling with user feedback
- **Loading States:** Loading indicators throughout the app
- **TypeScript:** Full type safety with custom interfaces

## Original Requirements Implemented

Based on the initial Polish requirements:
- ✅ 2 types of accounts: student and teacher
- ✅ Students can add courses to favorites and browse courses
- ✅ Teachers can add courses as PDF files
- ✅ Courses end with quizzes
- ✅ Only student accounts can be created from the application
- ✅ Admin account exists with username/password: admin
- ✅ Frontend built with Material UI
- ✅ Frontend built with JS + React (+ TypeScript)
- ✅ Backend built with Django
- ✅ MySQL database runs in Docker

## Security Considerations
- JWT tokens with refresh mechanism
- CORS configured for frontend-backend communication
- User input validation on both client and server
- File upload restrictions for PDFs
- Admin account protection (created via Django signals)

## Development Notes

### Starting the Application
1. Start MySQL: `docker-compose up -d`
2. Run backend migrations: `cd backend && python manage.py migrate`
3. Start Django server: `python manage.py runserver`
4. Start React frontend: `cd frontend && npm start`

### Polish Language Support
- All UI text in Polish
- Polish date formatting
- Currency formatting (PLN)
- Polish educational system terminology

## Testing
No specific test framework is configured yet. When adding tests:
- Backend: Use Django's built-in testing framework
- Frontend: Use React Testing Library (already installed)

## Admin Interface
The Django admin is configured with custom interfaces for all models:
- User management with type filtering
- Course approval workflow
- Content moderation tools
- Custom admin classes for all models


- instruktor ma dodawać kursy na platformę w formie pdf gotowych do przeglądania na stronie
- w kursie powinien znajdować się quiz z objaśnieniami, instruktor powinien mieć możliwość stworzyć ten kurs oraz dodać do niego objaśnienia

