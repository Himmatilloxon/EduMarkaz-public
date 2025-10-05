# 📑 EduManage GraphQL Task API

This document describes the **Task GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Task by ID

### Query

```graphql
query GetTask($task_id: UUID!) {
  task(task_id: $task_id) {
    id
    title
    description
    due_date
    type
    max_score
    task_link
    status
    course_id
    teacher_id
    session_id
    quiz_id
    created_at
    updated_at
    course { id title }
    teacher { id name surname }
    submissions_count
  }
}
```

### Variables

```graphql
{
  "task_id": "t1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "task": {
      "id": "t1",
      "title": "Homework 1",
      "description": "Basic algebra problems",
      "due_date": "2025-09-30",
      "type": "quiz",
      "max_score": 100,
      "task_link": "https://example.com/homework1",
      "status": "active",
      "course_id": "c1",
      "teacher_id": "t1",
      "session_id": "s1",
      "quiz_id": null,
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "course": { "id": "c1", "title": "Math Basics" },
      "teacher": { "id": "t1", "name": "Ali", "surname": "Karimov" },
      "submissions_count": 5
    }
  }
}
```

### ❌ Not Found

```graphql
{
  "data": {
    "task": null
  }
}
```

---

## 2️⃣ Get Tasks (List)

### Query

```graphql
query GetTasks($course_id: UUID, $session_id: UUID, $page: Int!, $size: Int!) {
  tasks(course_id: $course_id, session_id: $session_id, page: $page, size: $size) {
    id
    title
    description
    due_date
    type
    status
    course_id
    teacher_id
    session_id
    created_at
    updated_at
  }
}
```

### Variables

```graphql
{
  "course_id": "c1",
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "tasks": [
      {
        "id": "t1",
        "title": "Homework 1",
        "description": "Basic algebra problems",
        "due_date": "2025-09-30",
        "type": "quiz",
        "status": "active",
        "course_id": "c1",
        "teacher_id": "t1",
        "session_id": "s1",
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Create Task

### Mutation

```graphql
mutation CreateTask($input: TaskCreateInput!) {
  create_task(input: $input) {
    ... on TaskType {
      id
      title
      description
      due_date
      type
      status
      course_id
      teacher_id
      created_at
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
    "title": "Homework 1",
    "description": "Basic algebra problems",
    "due_date": "2025-09-30",
    "type": "quiz",
    "max_score": 100,
    "course_id": "c1",
    "teacher_id": "t1",
    "session_id": "s1"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_task": {
      "id": "t1",
      "title": "Homework 1",
      "description": "Basic algebra problems",
      "due_date": "2025-09-30",
      "type": "quiz",
      "status": "active",
      "course_id": "c1",
      "teacher_id": "t1",
      "created_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

### ❌ Error (Unauthenticated)

```graphql
{
  "data": {
    "create_task": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 4️⃣ Update Task

### Mutation

```graphql
mutation UpdateTask($task_id: UUID!, $input: TaskUpdateInput!) {
  update_task(task_id: $task_id, input: $input) {
    ... on TaskType {
      id
      title
      description
      due_date
      type
      status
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
  "task_id": "t1",
  "input": {
    "title": "Homework 1 - Updated",
    "description": "Updated problems"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_task": {
      "id": "t1",
      "title": "Homework 1 - Updated",
      "description": "Updated problems",
      "due_date": "2025-09-30",
      "type": "quiz",
      "status": "active",
      "updated_at": "2025-09-23T15:00:00Z"
    }
  }
}
```

### ❌ Error (Not Found)

```graphql
{
  "data": {
    "update_task": {
      "success": false,
      "message": "Task not found"
    }
  }
}
```

---

## 5️⃣ Delete Task

### Mutation

```graphql
mutation DeleteTask($task_id: UUID!) {
  delete_task(task_id: $task_id) {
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
  "task_id": "t1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_task": {
      "success": true,
      "message": "Task deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_task": {
      "success": false,
      "message": "Task not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user** (`current_user` in context).
* `TaskCreateInput` and `TaskUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
