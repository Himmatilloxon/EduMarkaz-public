# API Overview

This project provides a modular education management platform with REST and GraphQL APIs across multiple backend services.

## Main API Areas
- **User Management**: Registration, authentication, profile management
- **Education Centers**: CRUD for centers, teachers, students
- **Courses & Groups**: CRUD for courses, group management
- **Quizzes**: Quiz creation, attempts, and results
- **Notifications**: User and system notifications

## Example REST Endpoints
- `POST /auth/register` — Register a new user
- `POST /auth/login` — User login
- `GET /centers/` — List education centers
- `POST /courses/` — Create a new course

## Example GraphQL Queries
- `education_center(center_id: UUID!)` — Get education center by ID
- `education_centers(page: Int, size: Int)` — List centers (paginated)
- `my_education_center` — Get current user's center

## Example GraphQL Mutations
- `create_education_center(input: EducationCenterCreateInput!)`
- `update_education_center(center_id: UUID!, input: EducationCenterUpdateInput!)`
- `add_teacher_to_center(center_id: UUID!, teacher_id: UUID!)`

## Notes
- All endpoints require authentication unless otherwise specified.
- Example data and endpoints are for demonstration only.
