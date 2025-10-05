# 📑 EduManage GraphQL Schedule API

This document describes the **Schedule GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Schedule by ID

### Query

```graphql
query GetSchedule($schedule_id: UUID!) {
  schedule(schedule_id: $schedule_id) {
    id
    day_of_week
    start_time
    end_time
    status
    creator_id
    teacher_id
    group_id
    created_at
    updated_at
    teacher { id name surname }
    creator { id username }
    group { id title }
    sessions { id title }
  }
}
```

### Variables

```graphql
{
  "schedule_id": "sch1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "schedule": {
      "id": "sch1",
      "day_of_week": "mon",
      "start_time": "09:00:00",
      "end_time": "10:30:00",
      "status": "active",
      "creator_id": "u1",
      "teacher_id": "t1",
      "group_id": "g1",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "teacher": { "id": "t1", "name": "Ali", "surname": "Karimov" },
      "creator": { "id": "u1", "username": "admin" },
      "group": { "id": "g1", "title": "Group A" },
      "sessions": [ { "id": "s1", "title": "Session 1" } ]
    }
  }
}
```

---

## 2️⃣ Get Schedules (Paginated)

### Query

```graphql
query GetSchedules($page: Int!, $size: Int!, $group_id: UUID) {
  schedules(page: $page, size: $size, group_id: $group_id) {
    id
    day_of_week
    start_time
    end_time
    status
    group_id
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
    "schedules": [
      {
        "id": "sch1",
        "day_of_week": "mon",
        "start_time": "09:00:00",
        "end_time": "10:30:00",
        "status": "active",
        "group_id": "g1",
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Get Schedules by Day

### Query

```graphql
query GetSchedulesByDay($day_of_week: String!, $page: Int!, $size: Int!, $group_id: UUID) {
  schedules_by_day(day_of_week: $day_of_week, page: $page, size: $size, group_id: $group_id) {
    id
    day_of_week
    start_time
    end_time
    status
    group_id
  }
}
```

### Variables

```graphql
{
  "day_of_week": "mon",
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "schedules_by_day": [
      {
        "id": "sch1",
        "day_of_week": "mon",
        "start_time": "09:00:00",
        "end_time": "10:30:00",
        "status": "active",
        "group_id": "g1"
      }
    ]
  }
}
```

---

## 4️⃣ Create Schedule

### Mutation

```graphql
mutation CreateSchedule($input: ScheduleCreateInput!) {
  create_schedule(input: $input) {
    ... on ScheduleType {
      id
      day_of_week
      start_time
      end_time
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
    "group_id": "g1",
    "day_of_week": "mon",
    "start_time": "09:00:00",
    "end_time": "10:30:00",
    "teacher_id": "t1"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_schedule": {
      "id": "sch1",
      "day_of_week": "mon",
      "start_time": "09:00:00",
      "end_time": "10:30:00",
      "status": "active"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "create_schedule": {
      "success": false,
      "message": "Authentication required"
    }
  }
}
```

---

## 5️⃣ Update Schedule

### Mutation

```graphql
mutation UpdateSchedule($schedule_id: UUID!, $input: ScheduleUpdateInput!) {
  update_schedule(schedule_id: $schedule_id, input: $input) {
    ... on ScheduleType {
      id
      day_of_week
      start_time
      end_time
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
  "schedule_id": "sch1",
  "input": {
    "day_of_week": "tue",
    "start_time": "10:00:00",
    "end_time": "11:30:00"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_schedule": {
      "id": "sch1",
      "day_of_week": "tue",
      "start_time": "10:00:00",
      "end_time": "11:30:00",
      "status": "active"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "update_schedule": {
      "success": false,
      "message": "Schedule not found"
    }
  }
}
```

---

## 6️⃣ Delete Schedule

### Mutation

```graphql
mutation DeleteSchedule($schedule_id: UUID!) {
  delete_schedule(schedule_id: $schedule_id) {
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
  "schedule_id": "sch1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_schedule": {
      "success": true,
      "message": "Schedule deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_schedule": {
      "success": false,
      "message": "Schedule not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `ScheduleCreateInput` and `ScheduleUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
