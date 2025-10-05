# 📑 EduManage GraphQL Student API

This document describes the **Student GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Student by ID

### Query

```graphql
query GetStudent($student_id: UUID!) {
  student(student_id: $student_id) {
    id
    name
    surname
    bio
    latitude
    longitude
    is_local
    profile_image
    created_at
    updated_at
    user { id username }
    groups { id title }
  }
}
```

### Variables

```graphql
{
  "student_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "student": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "name": "Ali",
      "surname": "Karimov",
      "bio": "Enjoys math and science",
      "latitude": "41.3111",
      "longitude": "69.2797",
      "is_local": true,
      "profile_image": null,
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "user": { "id": "u1", "username": "ali_k" },
      "groups": [ { "id": "g1", "title": "Group A" } ]
    }
  }
}
```

### ❌ Not Found

```graphql
{
  "data": {
    "student": null
  }
}
```

---

## 2️⃣ Get Students (Paginated)

### Query

```graphql
query GetStudents($page: Int!, $size: Int!) {
  students(page: $page, size: $size) {
    id
    name
    surname
    is_local
    created_at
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
    "students": [
      {
        "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
        "name": "Ali",
        "surname": "Karimov",
        "is_local": true,
        "created_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Get Students by Education Center

### Query

```graphql
query CenterStudents($center_id: UUID!, $page: Int!, $size: Int!) {
  center_students(center_id: $center_id, page: $page, size: $size) {
    id
    name
    surname
    is_local
    created_at
  }
}
```

### Variables

```graphql
{
  "center_id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "center_students": [
      {
        "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
        "name": "Ali",
        "surname": "Karimov",
        "is_local": true,
        "created_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 4️⃣ Create Student

### Mutation

```graphql
mutation CreateStudent($input: StudentCreateInput!) {
  create_student(input: $input) {
    ... on StudentType {
      id
      name
      surname
      is_local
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
    "user_id": "u1",
    "name": "Ali",
    "surname": "Karimov",
    "bio": "Enjoys math and science",
    "is_local": true
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_student": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "name": "Ali",
      "surname": "Karimov",
      "is_local": true,
      "created_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

### ❌ Error (Unauthenticated)

```graphql
{
  "data": {
    "create_student": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 5️⃣ Update Student

### Mutation

```graphql
mutation UpdateStudent($student_id: UUID!, $input: StudentUpdateInput!) {
  update_student(student_id: $student_id, input: $input) {
    ... on StudentType {
      id
      name
      surname
      bio
      profile_image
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
  "student_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
  "input": {
    "bio": "Updated bio",
    "profile_image": "https://cdn.edumarkaz.uz/profiles/ali.png"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_student": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "name": "Ali",
      "surname": "Karimov",
      "bio": "Updated bio",
      "profile_image": "https://cdn.edumarkaz.uz/profiles/ali.png",
      "updated_at": "2025-09-23T15:00:00Z"
    }
  }
}
```

### ❌ Error (Not Found)

```graphql
{
  "data": {
    "update_student": {
      "success": false,
      "message": "Student not found"
    }
  }
}
```

---

## 6️⃣ Delete Student

### Mutation

```graphql
mutation DeleteStudent($student_id: UUID!) {
  delete_student(student_id: $student_id) {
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
  "student_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_student": {
      "success": true,
      "message": "Student deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_student": {
      "success": false,
      "message": "Student not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user** (checked via `current_user` in context).
* `StudentCreateInput` and `StudentUpdateInput` must match backend schema definitions.
* Errors return as `ErrorResponse { success, message }`.
