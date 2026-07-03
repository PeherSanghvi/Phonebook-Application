# Phonebook Application

A full-stack phonebook application for managing contacts with search, pagination, and validation.

## Tech Stack

**Backend**
- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy (async)
- Alembic
- Pydantic

**Frontend**
- Vue 3
- Vite
- Pinia
- Vue Router
- Axios
- Tailwind CSS

**Infrastructure**
- Docker
- Docker Compose
- nginx

## Quick Start with Docker

```bash
docker compose up --build
```

Services:

| Service | URL |
|---------|-----|
| Frontend | http://localhost |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |

## Local Development

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Start PostgreSQL locally or use Docker for db only
docker compose up db -d
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/contacts` | List contacts (search & pagination) |
| POST | `/api/v1/contacts` | Create contact |
| GET | `/api/v1/contacts/{id}` | Get contact by ID |
| PUT | `/api/v1/contacts/{id}` | Update contact |
| DELETE | `/api/v1/contacts/{id}` | Delete contact |
| GET | `/health` | Health check |

## Testing

### Backend

```bash
cd backend
pytest
```

Requires a PostgreSQL test database at `postgresql+asyncpg://postgres:postgres@localhost:5432/phonebook_test`.

### Frontend

```bash
cd frontend
npm test
```

## Project Structure

```
phonebook-app/
├── backend/
│   ├── app/
│   │   ├── controllers/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── alembic/
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── composables/
│   │   ├── router/
│   │   ├── services/
│   │   ├── stores/
│   │   └── views/
│   └── tests/
└── docker-compose.yml
```

## Features

- Create, read, update, and delete contacts
- Search by name or phone number
- Pagination
- Phone number validation (E.164)
- Email validation
- Duplicate phone/email detection
- Toast notifications
- Responsive UI
- Dockerized deployment

## License

MIT
