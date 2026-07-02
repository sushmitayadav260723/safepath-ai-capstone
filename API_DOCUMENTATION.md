# API Documentation

## Base URL

```
http://localhost:8000/api/v1/
```

## Authentication

All endpoints (except public ones) require authentication using JWT tokens.

### Login

Get access and refresh tokens.

**Endpoint:** `POST /auth/login/`

**Request Body:**
```json
{
  "username": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Login successful",
  "data": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

### Refresh Token

Refresh the access token using the refresh token.

**Endpoint:** `POST /auth/refresh/`

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Token refreshed",
  "data": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

## Floors API

### List Floors

Get all floors in the building.

**Endpoint:** `GET /floors/`

**Query Parameters:**
- `page` - Page number (default: 1)
- `page_size` - Items per page (default: 20, max: 100)

**Response:**
```json
{
  "success": true,
  "count": 5,
  "next": null,
  "previous": null,
  "page": 1,
  "page_size": 20,
  "total_pages": 1,
  "results": [
    {
      "id": 1,
      "floor_number": 1,
      "floor_name": "Ground Floor",
      "room_count": 15,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": 2,
      "floor_number": 2,
      "floor_name": "First Floor",
      "room_count": 12,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### Get Floor Details

Get details of a specific floor.

**Endpoint:** `GET /floors/{id}/`

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Floor retrieved successfully",
  "data": {
    "id": 1,
    "floor_number": 1,
    "floor_name": "Ground Floor",
    "room_count": 15,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
}
```

### Create Floor

Create a new floor.

**Endpoint:** `POST /floors/`

**Required Permissions:** Admin

**Request Body:**
```json
{
  "floor_number": 3,
  "floor_name": "Second Floor"
}
```

**Response:** 201 Created
```json
{
  "success": true,
  "code": "success",
  "message": "Floor created successfully",
  "data": {
    "id": 3,
    "floor_number": 3,
    "floor_name": "Second Floor",
    "room_count": 0,
    "created_at": "2024-01-20T14:00:00Z",
    "updated_at": "2024-01-20T14:00:00Z"
  }
}
```

### Update Floor

Update floor details.

**Endpoint:** `PUT /floors/{id}/`

**Required Permissions:** Admin

**Request Body:**
```json
{
  "floor_name": "Second Floor (Updated)"
}
```

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Floor updated successfully",
  "data": {
    "id": 3,
    "floor_number": 3,
    "floor_name": "Second Floor (Updated)",
    "room_count": 0,
    "created_at": "2024-01-20T14:00:00Z",
    "updated_at": "2024-01-20T15:30:00Z"
  }
}
```

### Delete Floor

Soft delete a floor.

**Endpoint:** `DELETE /floors/{id}/`

**Required Permissions:** Admin

**Response:** 204 No Content

## Rooms API

### List Rooms

Get all rooms with optional filtering.

**Endpoint:** `GET /rooms/`

**Query Parameters:**
- `floor` - Filter by floor ID
- `search` - Search by room name
- `page` - Page number (default: 1)
- `page_size` - Items per page (default: 20, max: 100)

**Response:**
```json
{
  "success": true,
  "count": 45,
  "next": "http://localhost:8000/api/v1/rooms/?page=2",
  "previous": null,
  "page": 1,
  "page_size": 20,
  "total_pages": 3,
  "results": [
    {
      "id": 1,
      "room_name": "Reception",
      "floor": 1,
      "floor_name": "Ground Floor",
      "x_coordinate": 100,
      "y_coordinate": 100,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### Get Room Details

Get detailed information about a specific room.

**Endpoint:** `GET /rooms/{id}/`

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Room retrieved successfully",
  "data": {
    "id": 1,
    "room_name": "Reception",
    "floor": 1,
    "floor_name": "Ground Floor",
    "x_coordinate": 100,
    "y_coordinate": 100,
    "connections_count": 3,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
}
```

### Get Room Connections

Get all connections for a specific room.

**Endpoint:** `GET /rooms/{id}/connections/`

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Connections retrieved successfully",
  "data": {
    "room_id": 1,
    "room_name": "Reception",
    "outgoing": [
      {
        "to_room__id": 2,
        "to_room__room_name": "Corridor 1",
        "distance": 10
      }
    ],
    "incoming": [
      {
        "from_room__id": 5,
        "from_room__room_name": "Lobby",
        "distance": 15
      }
    ],
    "total_connections": 2
  }
}
```

### Create Room

Create a new room.

**Endpoint:** `POST /rooms/`

**Required Permissions:** Admin

**Request Body:**
```json
{
  "room_name": "Conference Room A",
  "floor": 1,
  "x_coordinate": 150,
  "y_coordinate": 200
}
```

**Response:** 201 Created

### Update Room

Update room details.

**Endpoint:** `PUT /rooms/{id}/`

**Required Permissions:** Admin

**Request Body:**
```json
{
  "room_name": "Conference Room A (East Wing)",
  "x_coordinate": 160,
  "y_coordinate": 210
}
```

**Response:** 200 OK

### Delete Room

Soft delete a room.

**Endpoint:** `DELETE /rooms/{id}/`

**Required Permissions:** Admin

**Response:** 204 No Content

## Navigation API

### Calculate Route

Calculate the shortest path between two rooms.

**Endpoint:** `POST /navigate/route/`

**Request Body:**
```json
{
  "source": 1,
  "destination": 5
}
```

**Response:**
```json
{
  "success": true,
  "code": "success",
  "message": "Path calculated successfully",
  "data": {
    "source": 1,
    "destination": 5,
    "path": [
      "Reception",
      "Corridor 1",
      "Main Hall",
      "Staircase",
      "Conference Room A"
    ],
    "distance": 45,
    "found": true
  }
}
```

### Error Responses

**Invalid Input:**
```json
{
  "success": false,
  "code": "validation_error",
  "message": "Source and destination rooms must be different",
  "errors": {
    "source": ["Source and destination must be different"]
  }
}
```

**Room Not Found:**
```json
{
  "success": false,
  "code": "not_found",
  "message": "Source room with ID 999 not found",
  "errors": null
}
```

**No Path Found:**
```json
{
  "success": false,
  "code": "path_not_found",
  "message": "No path found between the selected rooms",
  "errors": null
}
```

## Connections API

### List Connections

Get all room connections.

**Endpoint:** `GET /connections/`

**Query Parameters:**
- `from_room` - Filter by source room
- `to_room` - Filter by destination room
- `page` - Page number
- `page_size` - Items per page

**Response:**
```json
{
  "success": true,
  "count": 50,
  "results": [
    {
      "id": 1,
      "from_room": 1,
      "from_room_name": "Reception",
      "to_room": 2,
      "to_room_name": "Corridor 1",
      "distance": 10,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### Create Connection

Create a new connection between rooms.

**Endpoint:** `POST /connections/`

**Required Permissions:** Admin

**Request Body:**
```json
{
  "from_room": 1,
  "to_room": 3,
  "distance": 25
}
```

**Response:** 201 Created

### Delete Connection

Remove a connection between rooms.

**Endpoint:** `DELETE /connections/{id}/`

**Required Permissions:** Admin

**Response:** 204 No Content

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created |
| 204 | No Content - Successful deletion |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource not found |
| 429 | Too Many Requests - Rate limited |
| 500 | Internal Server Error |

## Rate Limiting

- Anonymous users: 100 requests/hour
- Authenticated users: 1000 requests/hour
- API endpoints: 10 requests/second

Rate limit information is included in response headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1705342800
```

## Pagination

All list endpoints support pagination:

**Query Parameters:**
- `page` - Page number (1-indexed)
- `page_size` - Items per page (1-100)

**Response Format:**
```json
{
  "count": 150,
  "next": "http://localhost:8000/api/v1/rooms/?page=2",
  "previous": null,
  "page": 1,
  "page_size": 20,
  "total_pages": 8,
  "results": [...]
}
```

## Filtering & Search

### Search
Use the `search` parameter to search by name:
```
GET /api/v1/rooms/?search=reception
```

### Ordering
Use the `ordering` parameter to sort results:
```
GET /api/v1/rooms/?ordering=room_name
GET /api/v1/rooms/?ordering=-created_at  # Descending
```

## Error Handling

All error responses follow this format:

```json
{
  "success": false,
  "code": "error_code",
  "message": "Human-readable error message",
  "errors": {
    "field_name": ["Error description"]
  }
}
```

Common error codes:
- `validation_error` - Input validation failed
- `not_found` - Resource not found
- `permission_denied` - Insufficient permissions
- `throttled` - Rate limit exceeded
- `internal_server_error` - Server error

## Interactive API Documentation

- **Swagger UI**: `/api/schema/swagger-ui/`
- **ReDoc**: `/api/schema/redoc/`
- **OpenAPI Schema**: `/api/schema/`
