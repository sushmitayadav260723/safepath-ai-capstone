"""
Application constants for Smart Navigation.
"""

# API
API_VERSION = 'v1'
API_TITLE = 'Smart Navigation API'
API_DESCRIPTION = 'Campus indoor navigation system API'

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Error messages
ERROR_ROOM_NOT_FOUND = 'Room not found'
ERROR_FLOOR_NOT_FOUND = 'Floor not found'
ERROR_INVALID_CONNECTION = 'Invalid connection between rooms'
ERROR_PATH_NOT_FOUND = 'No path found between the selected rooms'
ERROR_SAME_ROOM = 'Source and destination must be different rooms'
ERROR_INVALID_INPUT = 'Invalid input provided'

# Success messages
SUCCESS_PATH_CALCULATED = 'Path calculated successfully'
SUCCESS_ROOM_CREATED = 'Room created successfully'
SUCCESS_ROOM_UPDATED = 'Room updated successfully'
SUCCESS_ROOM_DELETED = 'Room deleted successfully'

# Cache keys
CACHE_BUILDING_GRAPH = 'building_graph'
CACHE_FLOOR_ROOMS = 'floor_rooms_{}'
CACHE_ROOM_CONNECTIONS = 'room_connections_{}'

# Cache timeouts (in seconds)
CACHE_TIMEOUT_GRAPH = 3600  # 1 hour
CACHE_TIMEOUT_ROOMS = 1800  # 30 minutes

# Pathfinding
MAX_PATH_LENGTH = 100  # Maximum number of rooms in a path

# Logging
LOG_LEVEL_DEBUG = 'DEBUG'
LOG_LEVEL_INFO = 'INFO'
LOG_LEVEL_WARNING = 'WARNING'
LOG_LEVEL_ERROR = 'ERROR'
LOG_LEVEL_CRITICAL = 'CRITICAL'
