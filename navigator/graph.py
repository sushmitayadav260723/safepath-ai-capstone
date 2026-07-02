import heapq

from .models import Connection


def build_graph():
    graph = {}

    connections = Connection.objects.select_related(
        'from_room',
        'to_room'
    )

    for connection in connections:
        from_room = connection.from_room.room_name
        to_room = connection.to_room.room_name
        distance = connection.distance

        if from_room not in graph:
            graph[from_room] = {}

        if to_room not in graph:
            graph[to_room] = {}

        graph[from_room][to_room] = distance
        graph[to_room][from_room] = distance

    return graph


def shortest_path(start, end):
    graph = build_graph()

    queue = [(0, start, [])]
    visited = set()

    while queue:
        cost, node, path = heapq.heappop(queue)

        if node in visited:
            continue

        visited.add(node)

        path = path + [node]

        if node == end:
            return {
                'path': path,
                'distance': cost,
            }

        for neighbor, weight in graph.get(node, {}).items():
            if neighbor not in visited:
                heapq.heappush(
                    queue,
                    (cost + weight, neighbor, path)
                )

    return None
