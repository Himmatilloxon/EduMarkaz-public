# 📑 EduManage GraphQL Task Submission API

This document describes the **Task Submission GraphQL queries and mutations**.
It shows example queries, variables, and responses in ready-to-use format.

---

## 1️⃣ Get Task Submission by ID

### Query

```graphql
query GetTaskSubmission($submission_id: UUID!) {
  task_submission(submission_id: $submission_id) {
    id
    submission_link
    answer_text
    score
    feedback
    is_latest
    status
    task_id
    student_id
    created_at
    updated_at
    task { id title }
    student { id name surname }
  }
}
```

### Variables

```graphql
{
  "submission_id": "sub1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "task_submission": {
      "id": "sub1",
      "submission_link": "https://example.com/answers/sub1.pdf",
      "answer_text": "x=5",
      "score": 95,
      "feedback": "Good work",
      "is_latest": true,
      "status": "submitted",
      "task_id": "t1",
      "student_id": "s1",
      "created_at": "2025-09-23T12:34:56Z",
      "updated_at": "2025-09-23T12:34:56Z",
      "task": { "id": "t1", "title": "Homework 1" },
      "student": { "id": "s1", "name": "Ali", "surname": "Karimov" }
    }
  }
}
```

### ❌ Not Found

```graphql
{
  "data": {
    "task_submission": null
  }
}
```

---

## 2️⃣ Get Task Submissions (List)

### Query

```graphql
query GetTaskSubmissions($task_id: UUID, $student_id: UUID, $page: Int!, $size: Int!) {
  task_submissions(task_id: $task_id, student_id: $student_id, page: $page, size: $size) {
    id
    submission_link
    answer_text
    score
    feedback
    is_latest
    status
    task_id
    student_id
    created_at
    updated_at
  }
}
```

### Variables

```graphql
{
  "task_id": "t1",
  "page": 1,
  "size": 10
}
```

### ✅ Success

```graphql
{
  "data": {
    "task_submissions": [
      {
        "id": "sub1",
        "submission_link": "https://example.com/answers/sub1.pdf",
        "answer_text": "x=5",
        "score": 95,
        "feedback": "Good work",
        "is_latest": true,
        "status": "submitted",
        "task_id": "t1",
        "student_id": "s1",
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    ]
  }
}
```

---

## 3️⃣ Create Task Submission

### Mutation

```graphql
mutation CreateTaskSubmission($input: TaskSubmissionCreateInput!) {
  create_task_submission(input: $input) {
    ... on TaskSubmissionType {
      id
      submission_link
      answer_text
      score
      feedback
      is_latest
      status
      task_id
      student_id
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
    "task_id": "t1",
    "student_id": "s1",
    "submission_link": "https://example.com/answers/sub1.pdf",
    "answer_text": "x=5"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "create_task_submission": {
      "id": "sub1",
      "submission_link": "https://example.com/answers/sub1.pdf",
      "answer_text": "x=5",
      "score": null,
      "feedback": null,
      "is_latest": true,
      "status": "submitted",
      "task_id": "t1",
      "student_id": "s1",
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
    "create_task_submission": {
      "success": false,
      "message": "Failed to create submission: Student not found"
    }
  }
}
```

---

## 4️⃣ Update Task Submission

### Mutation

```graphql
mutation UpdateTaskSubmission($submission_id: UUID!, $input: TaskSubmissionUpdateInput!) {
  update_task_submission(submission_id: $submission_id, input: $input) {
    ... on TaskSubmissionType {
      id
      submission_link
      answer_text
      score
      feedback
      is_latest
      status
      task_id
      student_id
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
  "submission_id": "sub1",
  "input": {
    "score": 100,
    "feedback": "Excellent"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "update_task_submission": {
      "id": "sub1",
      "submission_link": "https://example.com/answers/sub1.pdf",
      "answer_text": "x=5",
      "score": 100,
      "feedback": "Excellent",
      "is_latest": true,
      "status": "graded",
      "task_id": "t1",
      "student_id": "s1",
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
    "update_task_submission": {
      "success": false,
      "message": "Submission not found"
    }
  }
}
```

---

## 5️⃣ Delete Task Submission

### Mutation

```graphql
mutation DeleteTaskSubmission($submission_id: UUID!) {
  delete_task_submission(submission_id: $submission_id) {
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
  "submission_id": "sub1"
}
```

### ✅ Success

```graphql
{
  "data": {
    "delete_task_submission": {
      "success": true,
      "message": "Submission deleted"
    }
  }
}
```

### ❌ Error

```graphql
{
  "data": {
    "delete_task_submission": {
      "success": false,
      "message": "Submission not found or delete failed"
    }
  }
}
```

---

## 🔑 Notes

* All mutations require an **authenticated user**.
* `TaskSubmissionCreateInput` and `TaskSubmissionUpdateInput` fields must match backend schema.
* Errors return as `ErrorResponse { success, message }`.
