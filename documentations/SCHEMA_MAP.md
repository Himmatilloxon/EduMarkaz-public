# 🗺️ Edu-Markaz Database Schema Map

## 📊 Schema Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           PostgreSQL Database                                   │
│                                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │  auth_app   │  │  edumarkaz  │  │  edumanage  │  │   eduquiz   │  │  public │ │
│  │             │  │             │  │             │  │             │  │         │ │
│  │ • users     │  │ • courses   │  │ • courses   │  │ • quizzes   │  │ • google│ │
│  │ • sms_verif │  │ • centers   │  │ • centers   │  │ • questions │  │   api   │ │
│  │ • telegram  │  │ • teachers  │  │ • teachers  │  │ • attempts  │  │ • geo-  │ │
│  │             │  │ • students  │  │ • students  │  │             │  │   cache │ │
│  │             │  │ • parents   │  │ • admins    │  │             │  │         │ │
│  │             │  │ • admins    │  │ • groups    │  │             │  │         │ │
│  │             │  │ • reviews   │  │ • schedules │  │             │  │         │ │
│  │             │  │ • likes     │  │ • sessions  │  │             │  │         │ │
│  │             │  │ • follows   │  │ • attendance│  │             │  │         │ │
│  │             │  │ • saved     │  │ • tasks     │  │             │  │         │ │
│  │             │  │ • billing   │  │ • submissions  │             │  │         │ │
│  │             │  │ • chat      │  │             │  │             │  │         │ │
│  │             │  │ • notifications│             │  │             │  │         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 🔗 Key Relationships

### Core Identity (auth_app)
```
users (UUID) ──┐
               ├── One-to-One ──► All other schemas
               └── Primary Key Reference
```

### Dual-Purpose Models
```
┌─────────────────┐    ┌─────────────────┐
│   edumarkaz     │    │   edumanage     │
│                 │    │                 │
│ • EducationCenter│    │ • EducationCenter│
│   - rating      │    │   - radius      │
│   - score       │    │   - local ops   │
│   - billing     │    │                 │
│                 │    │ • Teacher       │
│ • Teacher       │    │   - is_local    │
│   - avg_rating  │    │   - internal    │
│   - public      │    │                 │
│                 │    │ • Student       │
│ • Student       │    │   - is_local    │
│   - parent_rel  │    │   - attendance  │
│   - public      │    │                 │
│                 │    │ • Admin         │
│ • Admin         │    │   - internal    │
│   - public      │    │                 │
└─────────────────┘    └─────────────────┘
```

## 📋 Schema Purposes

### 🔐 auth_app (Core Identity & Permissions)
- **Purpose**: Central user management and authentication
- **Key Models**: `users`, `sms_verification`, `telegram_link_temp`
- **Relationships**: All other schemas reference `auth_app.users.id`

### 🌐 edumarkaz (Public Marketplace)
- **Purpose**: Public-facing marketplace features
- **Key Features**: 
  - Course discovery and enrollment
  - Social features (follows, likes, reviews)
  - Billing and subscriptions
  - Chat and notifications
- **Models**: `courses`, `education_centers`, `teachers`, `students`, `parents`, `reviews`, `likes`, `follows`, `saved`, `billing_plans`, `subscriptions`, `chat`, `notifications`

### 🏢 edumanage (Internal Management)
- **Purpose**: Education center's internal operations
- **Key Features**:
  - Teacher and student management
  - Class scheduling and sessions
  - Attendance tracking
  - Task assignments and submissions
- **Models**: `courses`, `education_centers`, `teachers`, `students`, `admins`, `groups`, `schedules`, `sessions`, `attendance`, `tasks`, `submissions`

### 📝 eduquiz (Assessment System)
- **Purpose**: Quiz and exam management
- **Key Features**:
  - Quiz creation and management
  - Question banks
  - Attempt tracking and scoring
- **Models**: `quizzes`, `questions`, `quiz_attempts`

### 🔧 public (Shared Utilities)
- **Purpose**: System-wide utilities and integrations
- **Key Features**:
  - API key management
  - Geocoding cache
- **Models**: `google_api_key_usage`, `geocode_cache`

## 🔄 Cross-Schema Relationships

### User Identity Flow
```
auth_app.users.id ──► edumarkaz.{entity}.id
                   └─► edumanage.{entity}.id
                   └─► eduquiz.{entity}.id (if applicable)
```

### Data Synchronization
- **Same User, Different Contexts**: A user can have profiles in both `edumarkaz` and `edumanage`
- **Shared References**: All schemas reference the same `auth_app.users.id`
- **Independent Operations**: Each schema can operate independently while sharing core identity

## 🎯 Design Benefits

1. **Logical Separation**: Clear boundaries between public and internal operations
2. **Scalability**: Each schema can be extracted to separate databases if needed
3. **Security**: Internal operations isolated from public marketplace
4. **Flexibility**: Different models for different contexts (public vs internal)
5. **Maintainability**: Clear ownership and responsibility per schema

## ⚠️ Important Notes

- **Duplicate Models**: Intentional design - same entities serve different purposes
- **Cross-Schema Queries**: Possible but should be used carefully
- **Data Consistency**: Ensure proper synchronization between schemas
- **Foreign Keys**: All reference `auth_app.users.id` for consistency
