# 📑 EduManage GraphQL Teacher API

This document describes the **Teacher GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Teacher by ID

### Query

```graphql
query GetTeacher($teacher_id: UUID!) {
  teacher(teacher_id: $teacher_id) {
    id
    name
    surname
    specialization
    experience
    bio
    latitude
    longitude
    is_local
    profile_image
    created_at
    updated_at
    user { id username }
    courses { id title }
  }
}
```

### Variables

```graphql
{
  "teacher_id": "t1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "teacher": {
      "id": "t1",
      "name": "Ali",
      "surname": "Karimov",
      "specialization": "math",
      "experience": 5,
      "bio": "Experienced math teacher",
      "latitude": "41.3111",
      "longitude": "69.2797",
      "is_local": true,
      "profile_image": null,
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "user": { "id": "u1", "username": "ali_k" },
      "courses": [ { "id": "c1", "title": "Math Basics" } ]
    }
  }
}
```

---

## 2️⃣ Get Teachers (Paginated)

### Query

```graphql
query GetTeachers($page: Int!, $size: Int!) {
  teachers(page: $page, size: $size) {
    id
    name
    surname
    specialization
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
    "teachers": [
      {
        "id": "t1",
        "name": "Ali",
        "surname": "Karimov",
        "specialization": "math",
        "is_local": true,
        "created_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Get Teachers by Education Center

### Query

```graphql
query CenterTeachers($center_id: UUID!, $page: Int!, $size: Int!) {
  center_teachers(center_id: $center_id, page: $page, size: $size) {
    id
    name
    surname
    specialization
    is_local
    created_at
  }
}
```

### Variables

```graphql
{
  "center_id": "c1",
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "center_teachers": [
      {
        "id": "t1",
        "name": "Ali",
        "surname": "Karimov",
        "specialization": "math",
        "is_local": true,
        "created_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 4️⃣ Create Teacher

### Mutation

```graphql
mutation CreateTeacher($input: TeacherCreateInput!) {
  create_teacher(input: $input) {
    ... on TeacherType {
      id
      name
      surname
      specialization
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
    "specialization": "math",
    "experience": 5,
    "bio": "Experienced math teacher",
    "is_local": true
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_teacher": {
      "id": "t1",
      "name": "Ali",
      "surname": "Karimov",
      "specialization": "math",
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
    "create_teacher": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 5️⃣ Update Teacher

### Mutation

```graphql
mutation UpdateTeacher($teacher_id: UUID!, $input: TeacherUpdateInput!) {
  update_teacher(teacher_id: $teacher_id, input: $input) {
    ... on TeacherType {
      id
      name
      surname
      specialization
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
  "teacher_id": "t1",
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
    "update_teacher": {
      "id": "t1",
      "name": "Ali",
      "surname": "Karimov",
      "specialization": "math",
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
    "update_teacher": {
      "success": false,
      "message": "Teacher not found"
    }
  }
}
```

---

## 6️⃣ Delete Teacher

### Mutation

```graphql
mutation DeleteTeacher($teacher_id: UUID!) {
  delete_teacher(teacher_id: $teacher_id) {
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
  "teacher_id": "t1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_teacher": {
      "success": true,
      "message": "Teacher deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_teacher": {
      "success": false,
      "message": "Teacher not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `TeacherCreateInput` and `TeacherUpdateInput` must match backend schema definitions.
* Errors return as `ErrorResponse { success, message }`.
