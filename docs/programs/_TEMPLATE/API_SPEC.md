# {{TITLE}} - API Specification

## Overview
TODO: Brief description of the API surface

## Base URL
```
TODO: e.g., https://api.example.com/v1
```

## Authentication
TODO: How do clients authenticate? (API key, OAuth, JWT, etc.)

---

## Endpoints

### Resource: TODO

#### GET /resource
**Description**: TODO

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| TODO | TODO | TODO     | TODO        |

**Response** (200):
```json
{
  "TODO": "example"
}
```

**Errors**:
- `400`: TODO
- `404`: TODO

---

#### POST /resource
**Description**: TODO

**Request Body**:
```json
{
  "TODO": "example"
}
```

**Response** (201):
```json
{
  "id": "generated-id",
  "TODO": "example"
}
```

---

## Data Models

### Model: TODO
```typescript
interface TODO {
  id: string;
  // TODO: Define fields
  createdAt: string;
  updatedAt: string;
}
```

## Error Format
All errors return:
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message"
  }
}
```

## Rate Limiting
TODO: Rate limit policy (e.g., 100 requests/minute per API key)
