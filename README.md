# Smart Job Board API

## Mission

Companies receive hundreds of job applications daily. Manually reviewing each resume is time-consuming and inconsistent. This API automates the initial screening process using AI to instantly score and rank candidates based on how well their resumes match job requirements.

## Solution

A REST API that:
1. **Companies post jobs** with required skills
2. **Candidates submit applications** with their resumes
3. **AI automatically scores each application** (0-100) and provides feedback
4. **Companies view ranked applicants** filtered by minimum score

The AI analyzes resume content against job descriptions and required skills, saving hours of manual screening while ensuring consistent evaluation.

## Tech Stack

FastAPI, PostgreSQL, OpenAI GPT-3.5, SQLAlchemy

## Quick Start

**1. Start Database**
```bash
docker run --name interview-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=testdb -p 5432:5432 -d postgres:15
```

**2. Setup Environment**
```bash
uv venv
.venv\Scripts\activate  # Windows
uv sync
```

**3. Configure `.env` file**
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/testdb
OPENAI_API_KEY=your_openai_api_key_here
```

**4. Run Application**
```bash
uv run uvicorn src.main:app --reload
```

API available at `http://localhost:8000`  
Swagger docs at `http://localhost:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/jobs` | Create job posting |
| POST | `/applicants` | Register applicant |
| POST | `/applications` | Submit application (AI scores automatically) |
| GET | `/jobs/{id}/applications?min_score=70` | Get qualified applicants |
| GET | `/applications/{id}` | View application with AI feedback |

## Example Workflow

```bash
# 1. Create a job
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"title":"Python Developer","description":"Need FastAPI expert","required_skills":"Python,FastAPI,PostgreSQL"}'

# 2. Register applicant
curl -X POST http://localhost:8000/applicants \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice","email":"alice@test.com","resume_text":"Python expert with 5 years FastAPI experience"}'

# 3. Submit application (AI scores automatically!)
curl -X POST http://localhost:8000/applications \
  -H "Content-Type: application/json" \
  -d '{"job_id":1,"applicant_id":1}'

# Response includes AI score and feedback:
# {"id":1,"ai_match_score":85,"ai_feedback":"Strong match - resume contains Python, FastAPI experience"}

# 4. Get qualified applicants (score >= 70)
curl http://localhost:8000/jobs/1/applications?min_score=70
```

## Key Features

- ✅ AI-powered resume screening with OpenAI GPT-3.5
- ✅ Automatic scoring (0-100) with detailed feedback
- ✅ Filter applicants by minimum score
- ✅ Prevents duplicate applications
- ✅ Clean, simple, maintainable code
