# Smart Navigation - AI-Agent Campus Indoor Navigation

[![Django](https://img.shields.io/badge/django-4.2.30-green)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/python-3.9+-blue)](https://www.python.org/)
[![REST Framework](https://img.shields.io/badge/drf-3.17.1-orange)](https://www.django-rest-framework.org/)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Smart Navigation is a Django web application for campus indoor navigation. It combines a graph-based shortest-path routing tool with an LLM-powered AI-agent layer that can understand natural-language route requests, resolve fuzzy room names, ask for clarification, and return turn-by-turn indoor routes.

The app still works offline without an LLM key by using a deterministic fallback parser. When `OPENAI_API_KEY` is configured, the navigation endpoint uses a real LLM planner agent.

## Features

### AI-Agent Navigation
- **LLM Planner Agent** - Understands natural-language requests such as "Guide me from Room A to Room B".
- **Room Resolver Agent** - Matches exact and fuzzy room names against the database.
- **Route Planner Agent** - Calls the existing `shortest_path` graph tool.
- **Navigation Response Agent** - Formats distance, floors, room coordinates, and route steps for the UI.
- **Clarification Handling** - Returns room options when the request is ambiguous.
- **Offline Fallback** - Keeps demos and tests working without an API key.

### Core Navigation
- **Multi-floor Building Navigation** - Supports rooms, floors, and inter-room connections.
- **Graph-Based Pathfinding** - Uses Dijkstra-style shortest path calculation.
- **Interactive Route UI** - Includes dropdown selection, natural-language prompt, mini-map, turn-by-turn steps, copy, and voice guidance.
- **REST API** - Provides both legacy route API and AI-agent route API.

### Engineering
- **Django + DRF Backend**
- **SQLite for Development**
- **Environment-Based Configuration**
- **Structured Logging**
- **Docker Files Included**
- **Automated Tests**

## Quick Start

### Prerequisites

- Python 3.9 or higher
- SQLite for development
- PostgreSQL and Redis are optional for production-style deployment
- OpenAI API key is optional, but required for full LLM behavior

### Installation

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd smart_navigation
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   On Linux/macOS:

   ```bash
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment:

   ```bash
   copy .env.example .env
   ```

   On Linux/macOS:

   ```bash
   cp .env.example .env
   ```

5. Enable full LLM AI-agent mode by adding your key to `.env`:

   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4.1-mini
   OPENAI_TIMEOUT_SECONDS=20
   ```

   If `OPENAI_API_KEY` is empty, the app uses deterministic fallback mode.

6. Run migrations:

   ```bash
   python manage.py migrate
   ```

7. Seed sample navigation data:

   ```bash
   python manage.py seed_navigation_data
   ```

8. Start the development server:

   ```bash
   python manage.py runserver
   ```

9. Open the app:

   ```text
   http://127.0.0.1:8000/navigate/
   ```

## Using The AI Agent

On the navigation page, use the **Ask AI Agent** box:

```text
Guide me from Room A to Room B
```

You can also use the dropdowns for source and destination. The frontend sends requests to the AI-agent endpoint:

```http
POST /api/v1/agent/navigate/
```

Example request:

```json
{
  "message": "Guide me from Room A to Room B",
  "source": "",
  "destination": "",
  "route_mode": "fast"
}
```

Example successful response:

```json
{
  "success": true,
  "message": "Route found from Room A to Room B.",
  "distance": 12,
  "floors": [1],
  "path": [
    {
      "room_name": "Room A",
      "floor_number": 1,
      "floor_name": "Ground Floor",
      "x": 0,
      "y": 0
    },
    {
      "room_name": "Room B",
      "floor_number": 1,
      "floor_name": "Ground Floor",
      "x": 0,
      "y": 0
    }
  ],
  "agent": {
    "status": "completed",
    "intent": "navigate",
    "agents_used": [
      "LLMPlannerAgent",
      "RoomResolverAgent",
      "RoutePlannerAgent",
      "NavigationResponseAgent"
    ],
    "tools_used": ["shortest_path"],
    "llm_enabled": true
  }
}
```

## API Endpoints

### Web Pages

- `GET /` - Home page
- `GET /navigate/` - Indoor navigation UI

### Navigation APIs

- `GET /api/route/?source=Room A&destination=Room B` - Legacy route API
- `POST /api/v1/agent/navigate/` - LLM AI-agent route API

### AI-Agent API Behavior

- Returns `200` when a route is found.
- Returns `400` when source or destination is missing.
- Returns `422` when the agent needs clarification for a room.
- Returns `404` when rooms are valid but no path exists.

## Project Structure

```text
smart_navigation/
├── smart_navigation/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── navigator/
│   ├── agents.py              # LLM planner, room resolver, and agent orchestration
│   ├── graph.py               # Shortest-path routing tool
│   ├── models.py              # Floor, Room, Connection models
│   ├── views.py               # Web views and API endpoints
│   ├── urls.py
│   ├── tests.py
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   ├── templates/
│   └── management/
│       └── commands/
│           └── seed_navigation_data.py
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── pyproject.toml
└── README.md
```

## LLM Agent Architecture

The route request flows through four logical agents:

1. **LLMPlannerAgent**
   Parses natural language and extracts route intent, source, and destination using OpenAI Responses API when configured.

2. **RoomResolverAgent**
   Validates extracted room names and performs fuzzy matching with confidence scores.

3. **RoutePlannerAgent**
   Calls the deterministic `shortest_path` tool from `navigator/graph.py`.

4. **NavigationResponseAgent**
   Builds the final JSON response for the UI, including route steps, floor data, coordinates, and agent metadata.

This means the project is a real LLM-backed AI-agent system when `OPENAI_API_KEY` is set, while still remaining reliable for offline college demos.

## Configuration

Key environment variables:

```env
ENVIRONMENT=development
DEBUG=True
SECRET_KEY=django-insecure-local-development-key
ALLOWED_HOSTS=127.0.0.1,localhost

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
OPENAI_TIMEOUT_SECONDS=20
```

Do not commit real API keys. Keep them in `.env`.

## Testing

Run the Django test suite:

```bash
python manage.py test navigator
```

Current coverage includes:

- Legacy route API
- AI-agent route API
- Natural-language fallback parsing
- Fuzzy room matching
- Clarification responses
- No-path handling
- Mocked LLM planner behavior

## Docker Setup

Build and run:

```bash
docker-compose up -d
```

Run migrations:

```bash
docker-compose exec web python manage.py migrate
```

Seed navigation data:

```bash
docker-compose exec web python manage.py seed_navigation_data
```

## Security Notes

- Store secrets in `.env`, not in source code.
- Use HTTPS in production.
- Set `DEBUG=False` in production.
- Use a strong `SECRET_KEY`.
- Restrict `ALLOWED_HOSTS` and CORS origins.
- Rotate API keys if exposed.

## Project Report Wording

You can describe this project as:

> An LLM AI-agent based smart indoor navigation system that uses a planner agent for natural-language understanding, a resolver agent for fuzzy room matching, and a graph-routing tool for shortest-path route generation.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Acknowledgments

- Django
- Django REST Framework
- OpenAI Responses API
- NetworkX and graph algorithm references
