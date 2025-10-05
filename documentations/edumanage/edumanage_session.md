# 📑 EduManage GraphQL Session API

This document describes the **Session GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Session by ID

### Query

```graphql
query GetSession($session_id: UUID!) {
  session(session_id: $session_id) {
    id
    description
    start_time
    end_time
    location
    notes
    course_id
    teacher_id
    created_at
    updated_at
    course { id title }
    teacher { id name surname }
    tasks { id title }
  }
}
```

### Variables

```graphql
{
  "session_id": "s1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "session": {
      "id": "s1",
      "description": "Introductory session",
      "start_time": "2025-09-23T09:00:00Z",
      "end_time": "2025-09-23T10:30:00Z",
      "location": "Room 101",
      "notes": "Bring notebook",
      "course_id": "c1",
      "teacher_id": "t1",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "course": { "id": "c1", "title": "Math Basics" },
      "teacher": { "id": "t1", "name": "Ali", "surname": "Karimov" },
      "tasks": [ { "id": "t1", "title": "Homework 1" } ]
    }
  }
}
```

---

## 2️⃣ Get Sessions (Paginated)

### Query

```graphql
query GetSessions($page: Int!, $size: Int!, $group_id: UUID) {
  sessions(page: $page, size: $size, group_id: $group_id) {
    id
    description
    start_time
    end_time
    location
    notes
    course_id
    teacher_id
    created_at
    updated_at
  }
}
```

### Variables

```graphql
{
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "sessions": [
      {
        "id": "s1",
        "description": "Introductory session",
        "start_time": "2025-09-23T09:00:00Z",
        "end_time": "2025-09-23T10:30:00Z",
        "location": "Room 101",
        "notes": "Bring notebook",
        "course_id": "c1",
        "teacher_id": "t1",
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Create Session

### Mutation

```graphql
mutation CreateSession($input: SessionCreateInput!) {
  create_session(input: $input) {
    ... on SessionType {
      id
      description
      start_time
      end_time
      location
      notes
      course_id
      teacher_id
      created_at
      updated_at
    }
    ... on ErrorResponse {
      success
      message
    }
  }
}
```

### Variables

```graphql
{
  "input": {
    "group_id": "g1",
    "course_id": "c1",
    "teacher_id": "t1",
    "date": "2025-09-23",
    "start_time": "09:00:00",
    "end_time": "10:30:00"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_session": {
      "id": "s1",
      "description": null,
      "start_time": "2025-09-23T09:00:00Z",
      "end_time": "2025-09-23T10:30:00Z",
      "location": null,
      "notes": null,
      "course_id": "c1",
      "teacher_id": "t1",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "create_session": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 4️⃣ Update Session

### Mutation

```graphql
mutation UpdateSession($session_id: UUID!, $input: SessionUpdateInput!) {
  update_session(session_id: $session_id, input: $input) {
    ... on SessionType {
      id
      description
      start_time
      end_time
      location
      notes
      course_id
      teacher_id
      created_at
      updated_at
    }
    ... on ErrorResponse {
      success
      message
    }
  }
}
```

### Variables

```graphql
{
  "session_id": "s1",
  "input": {
    "location": "Room 102",
    "notes": "Projector required"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_session": {
      "id": "s1",
      "description": "Introductory session",
      "start_time": "2025-09-23T09:00:00Z",
      "end_time": "2025-09-23T10:30:00Z",
      "location": "Room 102",
      "notes": "Projector required",
      "course_id": "c1",
      "teacher_id": "t1",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T15:00:00Z"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "update_session": {
      "success": false,
      "message": "Session not found"
    }
  }
}
```

---

## 5️⃣ Delete Session

### Mutation

```graphql
mutation DeleteSession($session_id: UUID!) {
  delete_session(session_id: $session_id) {
    ... on SuccessResponse {
      success
      message
    }
    ... on ErrorResponse {
      success
      message
    }
  }
}
```

### Variables

```graphql
{
  "session_id": "s1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_session": {
      "success": true,
      "message": "Session deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_session": {
      "success": false,
      "message": "Session not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `SessionCreateInput` and `SessionUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
