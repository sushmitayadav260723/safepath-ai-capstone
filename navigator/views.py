from django.contrib import messages
from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .agents import navigation_agent
from .graph import shortest_path
from .models import Room


def home(request):
    return render(request, 'home.html')


def rooms(request):
    room_list = Room.objects.select_related('floor').order_by(
        'floor__floor_number',
        'room_name'
    )
    return render(request, 'rooms.html', {'rooms': room_list})


def navigate(request):
    room_list = Room.objects.select_related('floor').order_by(
        'floor__floor_number',
        'room_name'
    )
    context = {'rooms': room_list}

    if request.method == 'POST':
        source = request.POST.get('source')
        destination = request.POST.get('destination')

        context.update({
            'source': source,
            'destination': destination,
        })

        if not source or not destination:
            messages.error(request, 'Please select both source and destination rooms.')
            return render(request, 'navigate.html', context)

        if source == destination:
            messages.error(request, 'Source and destination must be different rooms.')
            return render(request, 'navigate.html', context)

        result = shortest_path(source, destination)

        if result:
            context.update({
                'path': result['path'],
                'distance': result['distance'],
            })
        else:
            messages.error(request, 'No path found.')

    return render(request, 'navigate.html', context)


@api_view(['GET'])
@permission_classes([AllowAny])
def route_api(request):
    source = request.GET.get('source')
    destination = request.GET.get('destination')
    message = request.GET.get('message') or request.GET.get('query') or request.GET.get('prompt')

    if message or not source or not destination:
        response, status_code = navigation_agent({
            'source': source,
            'destination': destination,
            'message': message,
        })
        return Response(response, status=status_code)

    if source == destination:
        return Response(
            {'success': False, 'message': 'Source and destination must be different.'},
            status=400
        )

    result = shortest_path(source, destination)

    if result:
        # Fetch room details with floor information
        path_with_details = []
        floors = []

        for room_name in result['path']:
            try:
                room = Room.objects.select_related('floor').get(room_name=room_name)
                path_with_details.append({
                    'room_name': room.room_name,
                    'floor_number': room.floor.floor_number if room.floor else None,
                    'floor_name': room.floor.floor_name if room.floor else "Unknown",
                    'x': room.x_coordinate,
                    'y': room.y_coordinate,
                })
                if room.floor and room.floor.floor_number not in floors:
                    floors.append(room.floor.floor_number)
            except Room.DoesNotExist:
                # Fallback if room not found
                path_with_details.append({
                    'room_name': room_name,
                    'floor_number': None,
                    'floor_name': 'Unknown',
                    'x': None,
                    'y': None,
                })

        return Response({
            'success': True,
            'path': path_with_details,
            'distance': result['distance'],
            'floors': floors,
        })

    return Response(
        {'success': False, 'message': 'No path found.'},
        status=404
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def agent_navigate_api(request):
    response, status_code = navigation_agent(request.data or {}, session=request.session)
    return Response(response, status=status_code)
