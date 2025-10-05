# 📑 EduManage GraphQL Group API

This document describes the **Group GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Group by ID

### Query

```graphql
query GetGroup($group_id: UUID!) {
  group(group_id: $group_id) {
    id
    title
    description
    status
    creator_id
    course_id
    created_at
    updated_at
    course { id title }
    students { id name surname }
  }
}
```

### Variables

```graphql
{
  "group_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "group": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "title": "Group A",
      "description": "Beginner math group",
      "status": "active",
      "creator_id": "u1",
      "course_id": "c1",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "course": { "id": "c1", "title": "Math Basics" },
      "students": [ { "id": "s1", "name": "Ali", "surname": "Karimov" } ]
    }
  }
}
```

---

## 2️⃣ Get Groups by Course

### Query

```graphql
query GetCourseGroups($course_id: UUID!, $page: Int!, $size: Int!) {
  course_groups(course_id: $course_id, page: $page, size: $size) {
    id
    title
    description
    status
    course_id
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
    "course_groups": [
      {
        "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
        "title": "Group A",
        "description": "Beginner math group",
        "status": "active",
        "course_id": "c1",
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Create Group

### Mutation

```graphql
mutation CreateGroup($input: GroupCreateInput!) {
  create_group(input: $input) {
    ... on GroupType {
      id
      title
      description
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
    "title": "Group A",
    "description": "Beginner math group",
    "status": "active",
    "creator_id": "u1",
    "course_id": "c1"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_group": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "title": "Group A",
      "description": "Beginner math group",
      "status": "active"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "create_group": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 4️⃣ Update Group

### Mutation

```graphql
mutation UpdateGroup($group_id: UUID!, $input: GroupUpdateInput!) {
  update_group(group_id: $group_id, input: $input) {
    ... on GroupType {
      id
      title
      description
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
  "group_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
  "input": {
    "title": "Group A - Updated",
    "description": "Updated description"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_group": {
      "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
      "title": "Group A - Updated",
      "description": "Updated description",
      "status": "active"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "update_group": {
      "success": false,
      "message": "Group not found"
    }
  }
}
```

---

## 5️⃣ Delete Group

### Mutation

```graphql
mutation DeleteGroup($group_id: UUID!) {
  delete_group(group_id: $group_id) {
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
  "group_id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_group": {
      "success": true,
      "message": "Group deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_group": {
      "success": false,
      "message": "Group not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `GroupCreateInput` and `GroupUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
