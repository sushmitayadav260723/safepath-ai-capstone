"""LLM-powered navigation agents for indoor route planning."""
from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
import json
import logging
import re
import urllib.error
import urllib.request
from typing import Iterable

from django.conf import settings

from .graph import shortest_path
from .models import Room


MIN_CONFIDENCE = 0.72
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RoomCandidate:
    room: Room
    confidence: float


class OpenAIResponsesClient:
    """Minimal OpenAI Responses API client using the standard library."""

    endpoint = 'https://api.openai.com/v1/responses'

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or getattr(settings, 'OPENAI_API_KEY', '')
        self.model = model or getattr(settings, 'OPENAI_MODEL', 'gpt-4.1-mini')
        self.timeout = getattr(settings, 'OPENAI_TIMEOUT_SECONDS', 20)

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def complete_json(self, system_prompt: str, user_prompt: str, schema: dict) -> dict:
        body = {
            'model': self.model,
            'input': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            'text': {
                'format': {
                    'type': 'json_schema',
                    'name': 'navigation_agent_plan',
                    'schema': schema,
                    'strict': True,
                }
            },
        }

        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(body).encode('utf-8'),
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
            },
            method='POST',
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                response_body = json.loads(response.read().decode('utf-8'))
        except urllib.error.URLError as exc:
            logger.warning('LLM planner request failed: %s', exc)
            raise

        output_text = response_body.get('output_text')
        if not output_text:
            output_text = _extract_response_text(response_body)

        return json.loads(output_text)


def _extract_response_text(response_body: dict) -> str:
    output_parts = []
    for output_item in response_body.get('output', []):
        for content_item in output_item.get('content', []):
            text = content_item.get('text')
            if text:
                output_parts.append(text)
    return ''.join(output_parts)


def _normalize(value: str | None) -> str:
    if not value:
        return ''
    return re.sub(r'[^a-z0-9]+', ' ', value.lower()).strip()


def _candidate_payload(candidate: RoomCandidate) -> dict:
    room = candidate.room
    return {
        'room_name': room.room_name,
        'floor_number': room.floor.floor_number if room.floor else None,
        'floor_name': room.floor.floor_name if room.floor else 'Unknown',
        'confidence': round(candidate.confidence, 3),
    }


def _room_payload(room_name: str) -> dict:
    try:
        room = Room.objects.select_related('floor').get(room_name=room_name)
        return {
            'room_name': room.room_name,
            'floor_number': room.floor.floor_number if room.floor else None,
            'floor_name': room.floor.floor_name if room.floor else 'Unknown',
            'x': room.x_coordinate,
            'y': room.y_coordinate,
        }
    except Room.DoesNotExist:
        return {
            'room_name': room_name,
            'floor_number': None,
            'floor_name': 'Unknown',
            'x': None,
            'y': None,
        }


def _rank_rooms(room_text: str, rooms: Iterable[Room]) -> list[RoomCandidate]:
    target = _normalize(room_text)
    if not target:
        return []

    candidates = []
    for room in rooms:
        normalized_name = _normalize(room.room_name)
        if not normalized_name:
            continue

        confidence = SequenceMatcher(None, target, normalized_name).ratio()
        if target in normalized_name or normalized_name in target:
            confidence = max(confidence, 0.9)

        candidates.append(RoomCandidate(room=room, confidence=confidence))

    return sorted(candidates, key=lambda item: item.confidence, reverse=True)


def _available_room_context(rooms: Iterable[Room]) -> list[dict]:
    return [
        {
            'room_name': room.room_name,
            'floor_number': room.floor.floor_number if room.floor else None,
            'floor_name': room.floor.floor_name if room.floor else 'Unknown',
        }
        for room in rooms
    ]


def _planner_schema() -> dict:
    return {
        'type': 'object',
        'additionalProperties': False,
        'properties': {
            'intent': {
                'type': 'string',
                'enum': ['navigate', 'ask_clarification', 'unsupported'],
            },
            'source': {'type': ['string', 'null']},
            'destination': {'type': ['string', 'null']},
            'clarification_question': {'type': ['string', 'null']},
            'confidence': {'type': 'number'},
            'reasoning_summary': {'type': 'string'},
        },
        'required': [
            'intent',
            'source',
            'destination',
            'clarification_question',
            'confidence',
            'reasoning_summary',
        ],
    }


def run_llm_planner_agent(
    payload: dict,
    rooms: Iterable[Room],
    llm_client: OpenAIResponsesClient | None = None,
) -> dict | None:
    """Use an LLM to understand natural language and choose route inputs."""
    client = llm_client or OpenAIResponsesClient()
    if not client.is_configured:
        return None

    system_prompt = (
        'You are a campus indoor navigation planning agent. '
        'Extract the user intent, source room, and destination room. '
        'Only use room names from the available room list when possible. '
        'If the request is missing a start or destination, ask one concise '
        'clarification question. Return JSON only.'
    )
    user_prompt = json.dumps(
        {
            'user_payload': payload,
            'available_rooms': _available_room_context(rooms),
        },
        indent=2,
    )

    try:
        plan = client.complete_json(system_prompt, user_prompt, _planner_schema())
    except (json.JSONDecodeError, urllib.error.URLError, ValueError) as exc:
        logger.warning('LLM planner unavailable, using deterministic fallback: %s', exc)
        return None

    return {
        'intent': plan.get('intent') or 'navigate',
        'source': plan.get('source'),
        'destination': plan.get('destination'),
        'clarification_question': plan.get('clarification_question'),
        'confidence': plan.get('confidence', 0),
        'reasoning_summary': plan.get('reasoning_summary', ''),
        'model': client.model,
    }


def parse_navigation_intent(message: str | None) -> dict:
    """Extract source and destination from a simple natural language request."""
    text = (message or '').strip()
    if not text:
        return {'intent': 'navigate', 'source': None, 'destination': None}

    patterns = [
        r'\bfrom\s+(?P<source>.+?)\s+to\s+(?P<destination>.+)$',
        r'\bto\s+(?P<destination>.+?)\s+from\s+(?P<source>.+)$',
        r'\b(?:take|navigate|guide|go|route)\s+me\s+to\s+(?P<destination>.+)$',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return {
                'intent': 'navigate',
                'source': match.groupdict().get('source'),
                'destination': match.groupdict().get('destination'),
            }

    return {'intent': 'navigate', 'source': None, 'destination': text}


def resolve_room(room_text: str | None) -> dict:
    rooms = list(Room.objects.filter(deleted_at__isnull=True).select_related('floor'))
    ranked = _rank_rooms(room_text or '', rooms)

    if not ranked:
        return {
            'resolved': False,
            'room': None,
            'confidence': 0,
            'options': [],
        }

    best = ranked[0]
    exact_match = _normalize(room_text) == _normalize(best.room.room_name)
    if exact_match or best.confidence >= MIN_CONFIDENCE:
        return {
            'resolved': True,
            'room': best.room,
            'confidence': round(best.confidence, 3),
            'options': [_candidate_payload(candidate) for candidate in ranked[:3]],
        }

    return {
        'resolved': False,
        'room': None,
        'confidence': round(best.confidence, 3),
        'options': [_candidate_payload(candidate) for candidate in ranked[:3]],
    }


def build_route_response(
    source_room: Room,
    destination_room: Room,
    agent_context: dict | None = None,
) -> dict:
    agent_context = agent_context or {}
    result = shortest_path(source_room.room_name, destination_room.room_name)
    if not result:
        return {
            'success': False,
            'message': 'No path found.',
            'agent': {
                'status': 'failed',
                'reason': 'no_path',
                **agent_context,
            },
        }

    path_with_details = [_room_payload(room_name) for room_name in result['path']]
    floors = []
    for step in path_with_details:
        floor_number = step['floor_number']
        if floor_number is not None and floor_number not in floors:
            floors.append(floor_number)

    return {
        'success': True,
        'message': (
            f'Route found from {source_room.room_name} '
            f'to {destination_room.room_name}.'
        ),
        'path': path_with_details,
        'distance': result['distance'],
        'floors': floors,
        'agent': {
            'status': 'completed',
            'intent': 'navigate',
            'agents_used': [
                'LLMPlannerAgent',
                'RoomResolverAgent',
                'RoutePlannerAgent',
                'NavigationResponseAgent',
            ],
            'tools_used': ['shortest_path'],
            'source': source_room.room_name,
            'destination': destination_room.room_name,
            **agent_context,
        },
    }


def _apply_session_memory(payload: dict, session=None) -> tuple[dict, bool]:
    """Fill missing source/destination values from prior successful requests."""
    if not session:
        return payload, False

    memory = session.get('navigation_agent_memory') or {}
    if not memory:
        return payload, False

    updated_payload = dict(payload or {})
    source_text = updated_payload.get('source') or updated_payload.get('from')
    destination_text = updated_payload.get('destination') or updated_payload.get('to')

    memory_used = False
    if not source_text and memory.get('last_source'):
        updated_payload['source'] = memory['last_source']
        memory_used = True
    if not destination_text and memory.get('last_destination'):
        updated_payload['destination'] = memory['last_destination']
        memory_used = True

    return updated_payload, memory_used


def _store_session_memory(session, source: str, destination: str) -> None:
    if not session:
        return

    session['navigation_agent_memory'] = {
        'last_source': source,
        'last_destination': destination,
    }
    session.modified = True


def navigation_agent(
    payload: dict,
    llm_client: OpenAIResponsesClient | None = None,
    session=None,
) -> tuple[dict, int]:
    """
    Resolve a route request from explicit fields or natural language.

    Expected input supports:
    - source + destination
    - from + to
    - message/query/prompt such as "navigate from Room A to Room B"
    """
    rooms = list(Room.objects.filter(deleted_at__isnull=True).select_related('floor'))
    payload, memory_used = _apply_session_memory(payload, session)
    message = payload.get('message') or payload.get('query') or payload.get('prompt')
    llm_plan = run_llm_planner_agent(payload, rooms, llm_client)
    parsed = llm_plan or parse_navigation_intent(message)

    agent_context = {
        'llm_enabled': bool(llm_plan),
        'llm_model': llm_plan.get('model') if llm_plan else 'offline-fallback',
        'reasoning_summary': (
            llm_plan.get('reasoning_summary')
            if llm_plan
            else 'Used deterministic fallback parser.'
        ),
        'memory_used': memory_used,
    }

    if parsed.get('intent') == 'unsupported':
        return {
            'success': False,
            'message': 'I can help with indoor navigation routes only.',
            'agent': {
                'status': 'failed',
                'reason': 'unsupported_intent',
                **agent_context,
            },
        }, 400

    source_text = (
        payload.get('source')
        or payload.get('from')
        or parsed.get('source')
    )
    destination_text = (
        payload.get('destination')
        or payload.get('to')
        or parsed.get('destination')
    )

    if not source_text or not destination_text:
        return {
            'success': False,
            'message': (
                parsed.get('clarification_question')
                or 'Tell me both the starting room and destination.'
            ),
            'agent': {
                'status': 'needs_clarification',
                'missing': [
                    name for name, value in (
                        ('source', source_text),
                        ('destination', destination_text),
                    )
                    if not value
                ],
                **agent_context,
            },
        }, 400

    source_resolution = resolve_room(source_text)
    destination_resolution = resolve_room(destination_text)

    unresolved = {}
    if not source_resolution['resolved']:
        unresolved['source'] = {
            'input': source_text,
            'options': source_resolution['options'],
        }
    if not destination_resolution['resolved']:
        unresolved['destination'] = {
            'input': destination_text,
            'options': destination_resolution['options'],
        }

    if unresolved:
        return {
            'success': False,
            'message': 'I need you to choose the matching room.',
            'agent': {
                'status': 'needs_clarification',
                'unresolved': unresolved,
                **agent_context,
            },
        }, 422

    source_room = source_resolution['room']
    destination_room = destination_resolution['room']

    if source_room.id == destination_room.id:
        return {
            'success': False,
            'message': 'Source and destination must be different.',
            'agent': {
                'status': 'failed',
                'reason': 'same_room',
                **agent_context,
            },
        }, 400

    _store_session_memory(session, source_room.room_name, destination_room.room_name)

    response = build_route_response(source_room, destination_room, agent_context)
    return response, 200 if response['success'] else 404
