from django.test import TestCase
from django.test import override_settings
from rest_framework.test import APIClient

from .agents import navigation_agent
from .models import Connection
from .models import Floor
from .models import Room


class RouteApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        floor = Floor.objects.create(
            floor_number=1,
            floor_name='Ground Floor'
        )

        self.room_a = Room.objects.create(
            room_name='Room A',
            floor=floor
        )

        self.room_b = Room.objects.create(
            room_name='Room B',
            floor=floor
        )

        self.room_c = Room.objects.create(
            room_name='Room C',
            floor=floor
        )

        Connection.objects.create(
            from_room=self.room_a,
            to_room=self.room_b,
            distance=12
        )

    def test_returns_route_when_path_exists(self):
        response = self.client.get(
            '/api/route/',
            {
                'source': 'Room A',
                'destination': 'Room B',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(
            response.data['path'],
            [
                {
                    'room_name': 'Room A',
                    'floor_number': 1,
                    'floor_name': 'Ground Floor',
                    'x': 0,
                    'y': 0,
                },
                {
                    'room_name': 'Room B',
                    'floor_number': 1,
                    'floor_name': 'Ground Floor',
                    'x': 0,
                    'y': 0,
                },
            ]
        )
        self.assertEqual(response.data['distance'], 12)
        self.assertEqual(response.data['floors'], [1])

    def test_requires_source_and_destination(self):
        response = self.client.get('/api/route/')

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data['success'])

    def test_accepts_natural_language_route_requests_via_agent(self):
        response = self.client.get(
            '/api/route/',
            {'message': 'Please navigate from Room A to Room B'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['agent']['status'], 'completed')
        self.assertIn('LLMPlannerAgent', response.data['agent']['agents_used'])

    def test_returns_404_when_no_path_exists(self):
        response = self.client.get(
            '/api/route/',
            {
                'source': 'Room A',
                'destination': 'Room C',
            }
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.data['success'])


@override_settings(OPENAI_API_KEY='')
class NavigationAgentApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        floor = Floor.objects.create(
            floor_number=1,
            floor_name='Ground Floor'
        )

        self.room_a = Room.objects.create(
            room_name='Room A',
            floor=floor
        )
        self.room_b = Room.objects.create(
            room_name='Room B',
            floor=floor
        )
        self.room_c = Room.objects.create(
            room_name='Room C',
            floor=floor
        )

        Connection.objects.create(
            from_room=self.room_a,
            to_room=self.room_b,
            distance=12
        )

    def test_agent_returns_route_for_exact_rooms(self):
        response = self.client.post(
            '/api/v1/agent/navigate/',
            {
                'source': 'Room A',
                'destination': 'Room B',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['agent']['status'], 'completed')
        self.assertEqual(response.data['agent']['tools_used'], ['shortest_path'])
        self.assertEqual(response.data['path'][0]['room_name'], 'Room A')
        self.assertEqual(response.data['path'][-1]['room_name'], 'Room B')

    def test_agent_parses_natural_language_message(self):
        response = self.client.post(
            '/api/v1/agent/navigate/',
            {
                'message': 'Please navigate from room a to room b',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['distance'], 12)

    def test_agent_resolves_fuzzy_room_names(self):
        response = self.client.post(
            '/api/v1/agent/navigate/',
            {
                'source': 'rom a',
                'destination': 'rom b',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['agent']['source'], 'Room A')
        self.assertEqual(response.data['agent']['destination'], 'Room B')

    def test_agent_requests_missing_room_clarification(self):
        response = self.client.post(
            '/api/v1/agent/navigate/',
            {
                'source': 'Room A',
                'destination': 'Library',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 422)
        self.assertFalse(response.data['success'])
        self.assertEqual(response.data['agent']['status'], 'needs_clarification')
        self.assertIn('destination', response.data['agent']['unresolved'])

    def test_agent_requires_source_and_destination(self):
        response = self.client.post(
            '/api/v1/agent/navigate/',
            {'destination': 'Room B'},
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data['success'])
        self.assertIn('source', response.data['agent']['missing'])

    def test_agent_returns_404_when_no_path_exists(self):
        response = self.client.post(
            '/api/v1/agent/navigate/',
            {
                'source': 'Room A',
                'destination': 'Room C',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.data['success'])
        self.assertEqual(response.data['agent']['reason'], 'no_path')

    def test_agent_uses_llm_planner_when_configured(self):
        class FakeLLMClient:
            is_configured = True
            model = 'test-llm'

            def complete_json(self, system_prompt, user_prompt, schema):
                return {
                    'intent': 'navigate',
                    'source': 'Room A',
                    'destination': 'Room B',
                    'clarification_question': None,
                    'confidence': 0.98,
                    'reasoning_summary': 'Extracted route from natural language.',
                }

        response, status_code = navigation_agent(
            {'message': 'take me there please'},
            llm_client=FakeLLMClient()
        )

        self.assertEqual(status_code, 200)
        self.assertTrue(response['success'])
        self.assertTrue(response['agent']['llm_enabled'])
        self.assertEqual(response['agent']['llm_model'], 'test-llm')
        self.assertIn('LLMPlannerAgent', response['agent']['agents_used'])

    def test_agent_uses_session_memory_for_follow_up_requests(self):
        first_response = self.client.post(
            '/api/v1/agent/navigate/',
            {'message': 'Navigate from Room A to Room B'},
            format='json'
        )

        self.assertEqual(first_response.status_code, 200)

        follow_up_response = self.client.post(
            '/api/v1/agent/navigate/',
            {'message': 'Now go to Room B'},
            format='json'
        )

        self.assertEqual(follow_up_response.status_code, 200)
        self.assertTrue(follow_up_response.data['success'])
        self.assertEqual(follow_up_response.data['agent']['source'], 'Room A')
        self.assertEqual(follow_up_response.data['agent']['destination'], 'Room B')
        self.assertTrue(follow_up_response.data['agent']['memory_used'])
