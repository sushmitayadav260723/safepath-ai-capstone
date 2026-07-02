from django.core.management.base import BaseCommand

from navigator.models import Connection
from navigator.models import Floor
from navigator.models import Room


FLOOR_DATA = {
    1: {
        'name': 'Floor 1 - Administration',
        'rooms': [
            ('VC Office', 10, 10),
            ('Registrar Office', 30, 10),
            ('Accounts Dept', 55, 10),
            ('Lift/Stairs F1', 80, 10),
            ('Reception', 10, 70),
            ('Admission Lounge', 45, 70),
            ('Washrooms F1', 80, 70),
        ],
        'path': [
            'Reception',
            'Admission Lounge',
            'Washrooms F1',
            'Lift/Stairs F1',
            'Accounts Dept',
            'Registrar Office',
            'VC Office',
        ],
    },
    2: {
        'name': 'Floor 2 - Computer Science',
        'rooms': [
            ('SCSE Lab 1', 10, 10),
            ('SCSE Lab 2', 30, 10),
            ('SCSE Lab 3', 50, 10),
            ('Server Room', 72, 10),
            ('Stairs F2', 86, 35),
            ('Faculty Hub', 15, 70),
            ('SCSE Lab 4', 42, 70),
            ('Dean Office', 68, 70),
        ],
        'path': [
            'Faculty Hub',
            'SCSE Lab 4',
            'Dean Office',
            'Stairs F2',
            'Server Room',
            'SCSE Lab 3',
            'SCSE Lab 2',
            'SCSE Lab 1',
        ],
    },
    3: {
        'name': 'Floor 3 - Academic Block',
        'rooms': [
            ('Auditorium A', 28, 15),
            ('Auditorium B', 68, 15),
            ('Class 301', 15, 72),
            ('Class 302', 36, 72),
            ('Class 303', 58, 72),
            ('Placement Cell', 80, 72),
            ('Stairs F3', 90, 38),
        ],
        'path': [
            'Class 301',
            'Class 302',
            'Class 303',
            'Placement Cell',
            'Stairs F3',
            'Auditorium B',
            'Auditorium A',
        ],
    },
    4: {
        'name': 'Floor 4 - Law Block',
        'rooms': [
            ('Moot Court Room', 28, 25),
            ('Legal Aid Cell', 68, 15),
            ('Law Faculty', 68, 48),
            ('Main Corridor & Exhibits', 48, 78),
            ('Stairs F4', 88, 78),
        ],
        'path': [
            'Main Corridor & Exhibits',
            'Moot Court Room',
            'Law Faculty',
            'Legal Aid Cell',
            'Stairs F4',
        ],
    },
    5: {
        'name': 'Floor 5 - Library',
        'rooms': [
            ('Book Stacks & Reading Zone', 35, 45),
            ('Digital Zone', 76, 18),
            ('Research Hub', 76, 48),
            ('Exit/Lift F5', 76, 78),
        ],
        'path': [
            'Book Stacks & Reading Zone',
            'Digital Zone',
            'Research Hub',
            'Exit/Lift F5',
        ],
    },
}

VERTICAL_CONNECTIONS = [
    ('Lift/Stairs F1', 'Stairs F2', 15),
    ('Stairs F2', 'Stairs F3', 15),
    ('Stairs F3', 'Stairs F4', 15),
    ('Stairs F4', 'Exit/Lift F5', 15),
]


class Command(BaseCommand):
    help = 'Seed floors, rooms, and route connections for the five floor maps.'

    def handle(self, *args, **options):
        rooms_by_name = {}

        for floor_number, floor_data in FLOOR_DATA.items():
            floor, _ = Floor.objects.update_or_create(
                floor_number=floor_number,
                defaults={
                    'floor_name': floor_data['name'],
                }
            )

            for room_name, x_coordinate, y_coordinate in floor_data['rooms']:
                room, _ = Room.objects.update_or_create(
                    room_name=room_name,
                    defaults={
                        'floor': floor,
                        'x_coordinate': x_coordinate,
                        'y_coordinate': y_coordinate,
                    }
                )
                rooms_by_name[room_name] = room

        created_connections = 0

        for floor_data in FLOOR_DATA.values():
            created_connections += self.create_path_connections(
                rooms_by_name,
                floor_data['path']
            )

        for from_room, to_room, distance in VERTICAL_CONNECTIONS:
            created_connections += self.create_connection(
                rooms_by_name[from_room],
                rooms_by_name[to_room],
                distance
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {Floor.objects.count()} floors, '
                f'{Room.objects.count()} rooms, and '
                f'{Connection.objects.count()} connections. '
                f'{created_connections} new connections created.'
            )
        )

    def create_path_connections(self, rooms_by_name, path):
        created_count = 0

        for index in range(len(path) - 1):
            from_room = rooms_by_name[path[index]]
            to_room = rooms_by_name[path[index + 1]]
            created_count += self.create_connection(from_room, to_room, 10)

        return created_count

    def create_connection(self, from_room, to_room, distance):
        _, created = Connection.objects.get_or_create(
            from_room=from_room,
            to_room=to_room,
            defaults={
                'distance': distance,
            }
        )

        return 1 if created else 0
