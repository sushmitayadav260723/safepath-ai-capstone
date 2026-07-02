# TODO - Convert navigation into "AI agents like Google"

## Plan approval
- [x] Create an agent orchestration layer (navigator/agents.py)
- [x] Add fuzzy room resolution + clarification options
- [x] Expose new DRF endpoint: POST /api/v1/agent/navigate/
- [x] Keep existing shortest_path as the routing "tool"
- [x] Update UI to optionally use the new agent endpoint
- [x] Add tests for agent resolution + endpoint

## Implementation steps
- [x] Step 1: Inspect current routing service/endpoint behavior and standardize agent output
- [x] Step 2: Implement agents.py (intent parsing, room resolving, route planning, formatting)
- [x] Step 3: Wire endpoint in views.py + urls.py
- [x] Step 4: Update serializers/response format if needed
- [x] Step 5: Add unit tests + integration tests

## Verification
- [x] Run pytest
- [x] Run basic smoke tests for new endpoint

## Full LLM AI agent upgrade
- [x] Add OpenAI Responses API planner agent
- [x] Add LLM configuration through environment variables
- [x] Keep deterministic fallback for offline demos and tests
- [x] Add natural-language AI Agent prompt in the navigation UI
- [x] Add mocked LLM planner test coverage
