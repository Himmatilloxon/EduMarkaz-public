# 📑 EduManage GraphQL Education Center API

This document describes the **Education Center GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Education Center by ID

### Query

```graphql
query GetEducationCenter($center_id: UUID!) {
  education_center(center_id: $center_id) {
    id
    name
    description
    address
    region
    latitude
    longitude
    email
    website
    instagram
    telegram
    teachers_count
    students_count
    courses_count
    created_at
    updated_at
  }
}
```

### Variables

```graphql
{
  "center_id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "education_center": {
      "id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
      "name": "EduMarkaz",
      "description": "A top education center in Tashkent",
      "address": "123 Main St",
      "region": "tashkent",
      "latitude": "41.3111",
      "longitude": "69.2797",
      "email": "info@edumarkaz.uz",
      "website": "https://edumarkaz.uz",
      "instagram": "edumarkaz",
      "telegram": "edumarkaz_channel",
      "teachers_count": 5,
      "students_count": 120,
      "courses_count": 12,
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

---

## 2️⃣ Get Education Centers (Paginated)

### Query

```graphql
query GetEducationCenters($page: Int!, $size: Int!, $search: String, $region: String) {
  education_centers(page: $page, size: $size, search: $search, region: $region) {
    items {
      id
      name
      description
      region
      teachers_count
      students_count
      courses_count
    }
    pagination {
      total
      page
      size
      pages
    }
  }
}
```

### Variables

```graphql
{
  "page": 1,
  "size": 10,
  "search": "math",
  "region": "tashkent"
}
```

### ✅ Success

```graphql
{
  "data": {
    "education_centers": {
      "items": [
        {
          "id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
          "name": "EduMarkaz",
          "description": "A top education center in Tashkent",
          "region": "tashkent",
          "teachers_count": 5,
          "students_count": 120,
          "courses_count": 12
        }
      ],
      "pagination": {
        "total": 1,
        "page": 1,
        "size": 10,
        "pages": 1
      }
    }
  }
}
```

---

## 3️⃣ Get Current User's Education Center

### Query

```graphql
query MyEducationCenter {
  my_education_center {
    id
    name
    description
    region
    teachers_count
    students_count
    courses_count
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "my_education_center": {
      "id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
      "name": "EduMarkaz",
      "description": "A top education center in Tashkent",
      "region": "tashkent",
      "teachers_count": 5,
      "students_count": 120,
      "courses_count": 12
    }
  }
}
```

---

## 4️⃣ Create Education Center

### Mutation

```graphql
mutation CreateEducationCenter($input: EducationCenterCreateInput!) {
  create_education_center(input: $input) {
    ... on EducationCenterType {
      id
      name
      description
      region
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
    "name": "EduMarkaz",
    "description": "A top education center in Tashkent",
    "address": "123 Main St",
    "region": "tashkent",
    "email": "info@edumarkaz.uz",
    "website": "https://edumarkaz.uz",
    "instagram": "edumarkaz",
    "telegram": "edumarkaz_channel"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_education_center": {
      "id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
      "name": "EduMarkaz",
      "description": "A top education center in Tashkent",
      "region": "tashkent",
      "created_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "create_education_center": {
      "success": false,
      "message": "User already has an education center"
    }
  }
}
```

---

## 5️⃣ Update Education Center

### Mutation

```graphql
mutation UpdateEducationCenter($center_id: UUID!, $input: EducationCenterUpdateInput!) {
  update_education_center(center_id: $center_id, input: $input) {
    ... on EducationCenterType {
      id
      name
      description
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
  "center_id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
  "input": {
    "name": "EduMarkaz Updated",
    "description": "Updated center info"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_education_center": {
      "id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb",
      "name": "EduMarkaz Updated",
      "description": "Updated center info",
      "updated_at": "2025-09-23T15:00:00Z"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "update_education_center": {
      "success": false,
      "message": "You can only update your own education center"
    }
  }
}
```

---

## 6️⃣ Delete Education Center

### Mutation

```graphql
mutation DeleteEducationCenter($center_id: UUID!) {
  delete_education_center(center_id: $center_id) {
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
  "center_id": "c2a4f2f9-62ff-45a3-9fc4-9ad14d4a83fb"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_education_center": {
      "success": true,
      "message": "Education center deleted successfully"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_education_center": {
      "success": false,
      "message": "Education center not found"
    }
  }
}
```

---

## 7️⃣ Manage Teachers and Students

### Add Teacher

```graphql
mutation AddTeacher($center_id: UUID!, $teacher_id: UUID!) {
  add_teacher_to_center(center_id: $center_id, teacher_id: $teacher_id) {
    success
    message
  }
}
```

### Remove Teacher

```graphql
mutation RemoveTeacher($center_id: UUID!, $teacher_id: UUID!) {
  remove_teacher_from_center(center_id: $center_id, teacher_id: $teacher_id) {
    success
    message
  }
}
```

### Add Student

```graphql
mutation AddStudent($center_id: UUID!, $student_id: UUID!) {
  add_student_to_center(center_id: $center_id, student_id: $student_id) {
    success
    message
  }
}
```

### Remove Student

```graphql
mutation RemoveStudent($center_id: UUID!, $student_id: UUID!) {
  remove_student_from_center(center_id: $center_id, student_id: $student_id) {
    success
    message
  }
}
```

---

## 🔑 Notes

* `my_education_center` requires an **authenticated user**.
* Mutations enforce **ownership checks**: only the owner (creator user) can update or delete a center.
* Teacher/student management is also restricted to the owning user.
* Errors return `ErrorResponse { success, message }` for easy frontend handling.
