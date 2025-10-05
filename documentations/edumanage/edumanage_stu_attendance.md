# 📑 EduManage GraphQL Student Attendance API

This document describes the **Student Attendance GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Student Attendance by ID

### Query

```graphql
query GetStudentAttendance($attendance_id: UUID!) {
  student_attendance(attendance_id: $attendance_id) {
    id
    session_id
    student_id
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
  "attendance_id": "a1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "student_attendance": {
      "id": "a1",
      "session_id": "s1",
      "student_id": "st1",
      "status": "present",
      "note": "On time",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z"
    }
  }
}
```

### ❌ Not Found

```graphql
{
  "data": {
    "student_attendance": null
  }
}
```

---

## 2️⃣ Get Student Attendances (List)

### Query

```graphql
query GetStudentAttendances($session_id: UUID, $student_id: UUID, $page: Int!, $size: Int!) {
  student_attendances(session_id: $session_id, student_id: $student_id, page: $page, size: $size) {
    id
    session_id
    student_id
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
    "student_attendances": [
      {
        "id": "a1",
        "session_id": "s1",
        "student_id": "st1",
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

## 3️⃣ Create Student Attendance

### Mutation

```graphql
mutation CreateStudentAttendance($input: StudentAttendanceCreateInput!) {
  create_student_attendance(input: $input) {
    ... on StudentAttendanceType {
      id
      session_id
      student_id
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
    "student_id": "st1",
    "status": "present",
    "note": "On time"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_student_attendance": {
      "id": "a1",
      "session_id": "s1",
      "student_id": "st1",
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
    "create_student_attendance": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 4️⃣ Update Student Attendance

### Mutation

```graphql
mutation UpdateStudentAttendance($attendance_id: UUID!, $input: StudentAttendanceUpdateInput!) {
  update_student_attendance(attendance_id: $attendance_id, input: $input) {
    ... on StudentAttendanceType {
      id
      session_id
      student_id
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
  "attendance_id": "a1",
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
    "update_student_attendance": {
      "id": "a1",
      "session_id": "s1",
      "student_id": "st1",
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
    "update_student_attendance": {
      "success": false,
      "message": "Attendance not found"
    }
  }
}
```

---

## 5️⃣ Delete Student Attendance

### Mutation

```graphql
mutation DeleteStudentAttendance($attendance_id: UUID!) {
  delete_student_attendance(attendance_id: $attendance_id) {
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
  "attendance_id": "a1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_student_attendance": {
      "success": true,
      "message": "Attendance deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_student_attendance": {
      "success": false,
      "message": "Attendance not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `StudentAttendanceCreateInput` and `StudentAttendanceUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
