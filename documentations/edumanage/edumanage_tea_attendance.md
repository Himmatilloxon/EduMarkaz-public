# 📑 EduManage GraphQL Teacher Attendance API

This document describes the **Teacher Attendance GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Teacher Attendance by ID

### Query

```graphql
query GetTeacherAttendance($attendance_id: UUID!) {
  teacher_attendance(attendance_id: $attendance_id) {
    id
    session_id
    teacher_id
    status
    note
    created_at
    updated_at
    teacher { id name surname }
    session { id }
  }
}
```

### Variables

```graphql
{
  "attendance_id": "ta1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "teacher_attendance": {
      "id": "ta1",
      "session_id": "s1",
      "teacher_id": "t1",
      "status": "present",
      "note": "On time",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "teacher": { "id": "t1", "name": "Ali", "surname": "Karimov" },
      "session": { "id": "s1" }
    }
  }
}
```

### ❌ Not Found

```graphql
{
  "data": {
    "teacher_attendance": null
  }
}
```

---

## 2️⃣ Get Teacher Attendances (List)

### Query

```graphql
query GetTeacherAttendances($session_id: UUID, $teacher_id: UUID, $page: Int!, $size: Int!) {
  teacher_attendances(session_id: $session_id, teacher_id: $teacher_id, page: $page, size: $size) {
    id
    session_id
    teacher_id
    status
    note
    created_at
    updated_at
  }
}
```

### Variables

```graphql
{
  "session_id": "s1",
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "teacher_attendances": [
      {
        "id": "ta1",
        "session_id": "s1",
        "teacher_id": "t1",
        "status": "present",
        "note": "On time",
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Create Teacher Attendance

### Mutation

```graphql
mutation CreateTeacherAttendance($input: TeacherAttendanceCreateInput!) {
  create_teacher_attendance(input: $input) {
    ... on TeacherAttendanceType {
      id
      session_id
      teacher_id
      status
      note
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
    "session_id": "s1",
    "teacher_id": "t1",
    "status": "present",
    "note": "On time"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_teacher_attendance": {
      "id": "ta1",
      "session_id": "s1",
      "teacher_id": "t1",
      "status": "present",
      "note": "On time",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

### ❌ Error (Unauthenticated)

```graphql
{
  "data": {
    "create_teacher_attendance": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 4️⃣ Update Teacher Attendance

### Mutation

```graphql
mutation UpdateTeacherAttendance($attendance_id: UUID!, $input: TeacherAttendanceUpdateInput!) {
  update_teacher_attendance(attendance_id: $attendance_id, input: $input) {
    ... on TeacherAttendanceType {
      id
      session_id
      teacher_id
      status
      note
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
  "attendance_id": "ta1",
  "input": {
    "status": "absent",
    "note": "Sick"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_teacher_attendance": {
      "id": "ta1",
      "session_id": "s1",
      "teacher_id": "t1",
      "status": "absent",
      "note": "Sick",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T15:00:00Z"
    }
  }
}
```

### ❌ Error (Not Found)

```graphql
{
  "data": {
    "update_teacher_attendance": {
      "success": false,
      "message": "Attendance not found"
    }
  }
}
```

---

## 5️⃣ Delete Teacher Attendance

### Mutation

```graphql
mutation DeleteTeacherAttendance($attendance_id: UUID!) {
  delete_teacher_attendance(attendance_id: $attendance_id) {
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
  "attendance_id": "ta1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_teacher_attendance": {
      "success": true,
      "message": "Teacher attendance deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_teacher_attendance": {
      "success": false,
      "message": "Attendance not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `TeacherAttendanceCreateInput` and `TeacherAttendanceUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
