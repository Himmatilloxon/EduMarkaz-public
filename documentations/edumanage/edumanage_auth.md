# 📑 EduManage GraphQL Authentication Flow

This document describes the authentication flow exposed via **GraphQL mutations**.
It mirrors the REST flow but returns results in GraphQL **data/errors** instead of HTTP status codes.

Steps:

1. **Send SMS**
2. **Validate Code**
3. **Check Username**
4. **Register User**
5. **Login**

---

## 1️⃣ Send SMS

### Mutation

```graphql
mutation SendSMS($phone_number: String!) {
  send_sms(phone_number: $phone_number) {
    message
  }
}
```

### Variables

```graphql
{
  "phone_number": "+998901234567"
}
```

### ✅ Success

```graphql
{
  "data": {
    "send_sms": {
      "message": "SMS verification code sent successfully"
    }
  }
}
```

### ❌ Error - Phone already registered

```graphql
{
  "data": {
    "send_sms": null
  },
  "errors": [
    {
      "message": "This phone number is already registered.",
      "path": ["send_sms"]
    }
  ]
}
```

---

## 2️⃣ Validate Code

### Mutation

```graphql
mutation ValidateCode($phone_number: String!, $verification_code: String!) {
  validate_code(phone_number: $phone_number, verification_code: $verification_code) {
    message
  }
}
```

### Variables

```graphql
{
  "phone_number": "+998901234567",
  "verification_code": "123456"
}
```

### ✅ Success

```graphql
{
  "data": {
    "validate_code": {
      "message": "Code is valid"
    }
  }
}
```

### ❌ Error - Invalid or expired code

```graphql
{
  "data": {
    "validate_code": null
  },
  "errors": [
    {
      "message": "Invalid or expired code",
      "path": ["validate_code"]
    }
  ]
}
```

---

## 3️⃣ Check Username

### Mutation

```graphql
mutation CheckUsername($username: String!) {
  check_username(username: $username) {
    available
  }
}
```

### Variables

```graphql
{
  "username": "newuser123"
}
```

### ✅ Success

```graphql
{
  "data": {
    "check_username": {
      "available": true
    }
  }
}
```

### ❌ Error - Username already taken

```graphql
{
  "data": {
    "check_username": null
  },
  "errors": [
    {
      "message": "Username already taken",
      "path": ["check_username"]
    }
  ]
}
```

---

## 4️⃣ Register User

### Mutation

```graphql
mutation RegisterUser($input: RegisterInput!) {
  register_user(input: $input) {
    access_token
    token_type
    user {
      id
      username
      phone_number
      user_type
      user_status
      is_local
      created_at
      updated_at
    }
  }
}
```

### Variables

```graphql
{
  "input": {
    "phone_number": "+998901234567",
    "username": "newuser123",
    "password": "securePass123",
    "user_type": "student",
    "verification_code": "123456",
    "is_local": false
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "register_user": {
      "access_token": "eyJhbGciOiJIUzI1NiIsInR...",
      "token_type": "bearer",
      "user": {
        "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
        "username": "newuser123",
        "phone_number": "+998901234567",
        "user_type": "student",
        "user_status": "active",
        "is_local": false,
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    }
  }
}
```

### ❌ Error - Invalid or expired OTP

```graphql
{
  "data": {
    "register_user": null
  },
  "errors": [
    {
      "message": "Invalid or expired verification code",
      "path": ["register_user"]
    }
  ]
}
```

### ❌ Error - Username already taken

```graphql
{
  "data": {
    "register_user": null
  },
  "errors": [
    {
      "message": "Username already taken",
      "path": ["register_user"]
    }
  ]
}
```

### ❌ Error - Phone already registered

```graphql
{
  "data": {
    "register_user": null
  },
  "errors": [
    {
      "message": "This phone number is already registered.",
      "path": ["register_user"]
    }
  ]
}
```

---

## 5️⃣ Login

### Mutation

```graphql
mutation Login($input: LoginInput!) {
  login(input: $input) {
    access_token
    token_type
    user {
      id
      username
      phone_number
      user_type
      user_status
      is_local
      created_at
      updated_at
    }
  }
}
```

### Variables

```graphql
{
  "input": {
    "identifier": "newuser123",
    "password": "securePass123"
  }
}
```

### ✅ Success

```graphql
{
  "data": {
    "login": {
      "access_token": "eyJhbGciOiJIUzI1NiIsInR...",
      "token_type": "bearer",
      "user": {
        "id": "b77a8a7e-6cf9-4a4d-932b-0a8edb7632bb",
        "username": "newuser123",
        "phone_number": "+998901234567",
        "user_type": "student",
        "user_status": "active",
        "is_local": false,
        "created_at": "2025-09-23T12:34:56Z",
        "updated_at": "2025-09-23T12:34:56Z"
      }
    }
  }
}
```

### ❌ Error - Invalid credentials

```graphql
{
  "data": {
    "login": null
  },
  "errors": [
    {
      "message": "Invalid credentials",
      "path": ["login"]
    }
  ]
}
```

---

## 🔑 Notes

* GraphQL always returns `200 OK`. Errors appear in the `"errors"` array, not as HTTP codes.
* Frontend must check both `data` and `errors` in every response.
* OTP codes are **single-use**: once successfully used for registration, they are deleted.
