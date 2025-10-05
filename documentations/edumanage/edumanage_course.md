# 📑 EduManage GraphQL Course API

This document describes the **Course-related GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get a Course by ID

### Query

```graphql
query GetCourse($course_id: UUID!) {
  course(course_id: $course_id) {
    id
    title
    description
    category_type
    price
    discount
    duration
    start_date
    end_date
    region
    latitude
    longitude
    youtube_url
    status
    creator_id
    teacher_id
    created_at
    updated_at
    teacher { id name surname }
    groups { id title }
    tasks { id title }
    sessions { id title }
  }
}
```

### Variables

```graphql
{
  "course_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "course": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "title": "Math Basics",
      "description": "Introductory math course",
      "category_type": "science",
      "price": 200,
      "discount": 10,
      "duration": "3 months",
      "start_date": "2025-10-01T00:00:00Z",
      "end_date": "2026-01-01T00:00:00Z",
      "region": "tashkent",
      "latitude": "41.3111",
      "longitude": "69.2797",
      "youtube_url": null,
      "status": "active",
      "creator_id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
      "teacher_id": "e1b7e2c6-9a40-4bcb-8dcb-ecfd0e8a4c43",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "teacher": { "id": "e1b7e2c6-9a40-4bcb-8dcb-ecfd0e8a4c43", "name": "Ali", "surname": "Karimov" },
      "groups": [ { "id": "g1", "title": "Group A" } ],
      "tasks": [ { "id": "t1", "title": "Homework 1" } ],
      "sessions": [ { "id": "s1", "title": "Session 1" } ]
    }
  }
}
```

---

## 2️⃣ Get Courses (Paginated)

### Query

```graphql
query GetCourses($page: Int!, $size: Int!) {
  courses(page: $page, size: $size) {
    id
    title
    price
    status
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
    "courses": [
      {
        "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
        "title": "Math Basics",
        "price": 200,
        "status": "active",
        "created_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Create Course

### Mutation

```graphql
mutation CreateCourse($input: CourseCreateInput!) {
  create_course(input: $input) {
    ... on CourseType {
      id
      title
      price
      status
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
    "title": "Math Basics",
    "description": "Introductory math course",
    "category_type": "science",
    "price": 200,
    "discount": 10,
    "duration": "3 months",
    "region": "tashkent",
    "creator_id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
    "teacher_id": "e1b7e2c6-9a40-4bcb-8dcb-ecfd0e8a4c43"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_course": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "title": "Math Basics",
      "price": 200,
      "status": "active"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "create_course": {
      "success": false,
      "message": "Failed to create course: Teacher not found"
    }
  }
}
```

---

## 4️⃣ Update Course

### Mutation

```graphql
mutation UpdateCourse($course_id: UUID!, $input: CourseUpdateInput!) {
  update_course(course_id: $course_id, input: $input) {
    ... on CourseType {
      id
      title
      price
      status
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
  "course_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
  "input": {
    "title": "Updated Math",
    "price": 250
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_course": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "title": "Updated Math",
      "price": 250,
      "status": "active"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "update_course": {
      "success": false,
      "message": "Course not found"
    }
  }
}
```

---

## 5️⃣ Delete Course

### Mutation

```graphql
mutation DeleteCourse($course_id: UUID!) {
  delete_course(course_id: $course_id) {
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
  "course_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_course": {
      "success": true,
      "message": "Course deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_course": {
      "success": false,
      "message": "Course not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All queries require an **authenticated user** (`current_user` in context).
* `CourseCreateInput` and `CourseUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse` union type.
