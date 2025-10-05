import strawberry
from typing import List, Optional
import uuid
from datetime import datetime, time, date

from shared.enums import UserType as UserTypeEnum, UserStatus, AttendanceStatus, TaskStatus, TaskType as TaskTypeEnum, \
    SubmissionStatus


# -------------------
# Lite Types
# -------------------
@strawberry.type
class UserLiteType:
    id: uuid.UUID
    username: str


@strawberry.type
class TeacherLiteType:
    id: uuid.UUID
    name: Optional[str]
    surname: Optional[str]


@strawberry.type
class StudentLiteType:
    id: uuid.UUID
    name: Optional[str]
    surname: Optional[str]


@strawberry.type
class CourseLiteType:
    id: uuid.UUID
    title: str


@strawberry.type
class GroupLiteType:
    id: uuid.UUID
    title: str


@strawberry.type
class SessionLiteType:
    id: uuid.UUID
    title: str


@strawberry.type
class TaskLiteType:
    id: uuid.UUID
    title: str


@strawberry.type
class TaskSubmissionLiteType:
    id: uuid.UUID
    submission_link: Optional[str]
    answer_text: Optional[str]
    score: Optional[int]
    status: SubmissionStatus


@strawberry.type
class ScheduleLiteType:
    id: uuid.UUID
    day_of_week: str
    start_time: str
    end_time: str


@strawberry.type
class StudentAttendanceLiteType:
    id: uuid.UUID
    session_id: uuid.UUID
    student_id: uuid.UUID
    status: str
    note: Optional[str]
    created_at: datetime
    updated_at: datetime


@strawberry.type
class TeacherAttendanceLiteType:
    id: uuid.UUID
    session_id: uuid.UUID
    teacher_id: uuid.UUID
    status: str
    note: Optional[str]
    created_at: datetime
    updated_at: datetime


# -------------------
# Auth Types
# -------------------
@strawberry.type
class MessageResponse:
    message: str


@strawberry.type
class UsernameAvailability:
    available: bool


@strawberry.input
class RegisterInput:
    phone_number: Optional[str]
    username: str
    password: str
    user_type: str
    verification_code: str
    is_local: bool = False


@strawberry.input
class LoginInput:
    identifier: str
    password: str


@strawberry.type
class UserGQLType(UserLiteType):
    """Full User type"""
    phone_number: Optional[str]
    user_type: UserTypeEnum
    user_status: UserStatus
    is_local: bool
    created_at: datetime
    updated_at: datetime


@strawberry.type
class AuthPayload:
    access_token: str
    token_type: str
    user: UserGQLType


# -------------------
# Core Types
# -------------------
@strawberry.type
class EducationCenterType:
    id: uuid.UUID
    name: Optional[str]
    description: Optional[str]
    address: Optional[str]
    latitude: Optional[str]
    longitude: Optional[str]
    email: Optional[str]
    website: Optional[str]
    instagram: Optional[str]
    telegram: Optional[str]
    region: str
    radius: Optional[int]
    profile_image: Optional[str]
    created_at: datetime
    updated_at: datetime

    # Relationships
    user: Optional[UserLiteType] = None
    teachers: Optional[List[TeacherLiteType]] = None
    students: Optional[List[StudentLiteType]] = None
    courses: Optional[List[CourseLiteType]] = None


@strawberry.type
class TeacherType(TeacherLiteType):
    specialization: str
    experience: Optional[int]
    bio: Optional[str]
    latitude: Optional[str]
    longitude: Optional[str]
    is_local: bool
    profile_image: Optional[str]
    created_at: datetime
    updated_at: datetime

    # Relationships
    user: Optional[UserLiteType] = None
    courses: Optional[List[CourseLiteType]] = None
    students_count: Optional[int] = None


@strawberry.type
class StudentType(StudentLiteType):
    bio: Optional[str]
    latitude: Optional[str]
    longitude: Optional[str]
    is_local: bool
    profile_image: Optional[str]
    created_at: datetime
    updated_at: datetime

    # Relationships
    user: Optional[UserLiteType] = None
    groups: Optional[List[GroupLiteType]] = None
    submissions_count: Optional[int] = None


@strawberry.type
class CourseType(CourseLiteType):
    description: Optional[str]
    category_type: str
    price: int
    discount: int
    duration: Optional[str]
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    region: str
    latitude: Optional[str]
    longitude: Optional[str]
    youtube_url: Optional[str]
    status: str
    creator_id: uuid.UUID
    teacher_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    # Relationships
    teacher: Optional[TeacherLiteType] = None
    groups: Optional[List[GroupLiteType]] = None
    tasks: Optional[List["TaskLiteType"]] = None
    sessions: Optional[List["SessionLiteType"]] = None


@strawberry.type
class GroupType(GroupLiteType):
    description: Optional[str]
    status: str
    creator_id: uuid.UUID
    course_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    # Relationships
    course: Optional[CourseLiteType] = None
    students: Optional[List[StudentLiteType]] = None


@strawberry.type
class TaskType(TaskLiteType):
    description: Optional[str]
    due_date: Optional[date]
    type: TaskTypeEnum
    max_score: Optional[int]
    task_link: Optional[str]
    status: TaskStatus
    course_id: uuid.UUID
    teacher_id: uuid.UUID
    session_id: Optional[uuid.UUID]
    quiz_id: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime

    # Relationships
    course: Optional[CourseLiteType] = None
    teacher: Optional[TeacherLiteType] = None
    submissions_count: Optional[int] = None


@strawberry.type
class ScheduleType(ScheduleLiteType):
    status: str
    creator_id: uuid.UUID
    teacher_id: uuid.UUID
    group_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    # Relationships (lite to prevent recursion)
    teacher: Optional[TeacherLiteType] = None
    creator: Optional[UserLiteType] = None
    group: Optional[GroupLiteType] = None
    sessions: Optional[List[SessionLiteType]] = None


@strawberry.type
class SessionType(SessionLiteType):
    description: Optional[str]
    start_time: datetime
    end_time: datetime
    location: Optional[str]
    notes: Optional[str]
    course_id: uuid.UUID
    teacher_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    # Relationships
    course: Optional[CourseLiteType] = None
    teacher: Optional[TeacherLiteType] = None
    tasks: Optional[List[TaskLiteType]] = None


@strawberry.type
class TaskSubmissionType(TaskSubmissionLiteType):
    feedback: Optional[str]
    is_latest: bool
    task_id: uuid.UUID
    student_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    # Relationships
    task: Optional["TaskLiteType"] = None
    student: Optional["StudentLiteType"] = None


@strawberry.type
class StudentAttendanceType(StudentAttendanceLiteType):
    # Relationships
    student: Optional["StudentLiteType"] = None
    session: Optional["SessionLiteType"] = None


@strawberry.type
class TeacherAttendanceType(TeacherAttendanceLiteType):
    teacher: Optional["TeacherLiteType"] = None
    session: Optional["SessionLiteType"] = None


# Input Types
@strawberry.input
class EducationCenterCreateInput:
    """Input for creating EducationCenter"""
    name: str
    description: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    instagram: Optional[str] = None
    telegram: Optional[str] = None
    region: str = "unknown"
    radius: Optional[int] = None
    profile_image: Optional[str] = None


@strawberry.input
class EducationCenterUpdateInput:
    """Input for updating EducationCenter"""
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    instagram: Optional[str] = None
    telegram: Optional[str] = None
    region: Optional[str] = None
    radius: Optional[int] = None
    profile_image: Optional[str] = None


@strawberry.input
class TeacherCreateInput:
    """Input for creating Teacher"""
    user_id: uuid.UUID
    name: str
    surname: str
    specialization: str = "undefined"
    experience: Optional[int] = None
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: bool = True
    profile_image: Optional[str] = None


@strawberry.input
class StudentCreateInput:
    """Input for creating Student"""
    user_id: uuid.UUID
    name: str
    surname: str
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: bool = True
    profile_image: Optional[str] = None


@strawberry.input
class TeacherUpdateInput:
    """Input for updating Teacher"""
    name: Optional[str] = None
    surname: Optional[str] = None
    specialization: Optional[str] = None
    experience: Optional[int] = None
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: Optional[bool] = None
    profile_image: Optional[str] = None


@strawberry.input
class StudentUpdateInput:
    """Input for updating Student"""
    name: Optional[str] = None
    surname: Optional[str] = None
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: Optional[bool] = None
    profile_image: Optional[str] = None


@strawberry.input
class CourseCreateInput:
    """Input for creating Course"""
    title: str
    description: Optional[str] = None
    category_type: str = "all"
    price: int = 0
    discount: int = 0
    duration: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    region: str = "unknown"
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    youtube_url: Optional[str] = None
    status: str = "active"
    creator_id: uuid.UUID
    teacher_id: uuid.UUID


@strawberry.input
class CourseUpdateInput:
    """Input for updating Course"""
    title: Optional[str] = None
    description: Optional[str] = None
    category_type: Optional[str] = None
    price: Optional[int] = None
    discount: Optional[int] = None
    duration: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    region: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    youtube_url: Optional[str] = None
    status: Optional[str] = None
    teacher_id: Optional[uuid.UUID] = None


@strawberry.input
class GroupCreateInput:
    """Input for creating Group"""
    title: str
    description: Optional[str] = None
    status: str = "active"
    creator_id: uuid.UUID
    course_id: uuid.UUID


@strawberry.input
class GroupUpdateInput:
    """Input for updating Group"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


@strawberry.input
class ScheduleCreateInput:
    group_id: uuid.UUID
    day_of_week: str  # expects values like "mon", "tue", etc. from WeekDays enum
    start_time: time
    end_time: time
    teacher_id: uuid.UUID


@strawberry.input
class ScheduleUpdateInput:
    day_of_week: Optional[str] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    status: Optional[str] = None
    teacher_id: Optional[uuid.UUID] = None


@strawberry.input
class SessionCreateInput:
    schedule_id: Optional[uuid.UUID] = None
    group_id: uuid.UUID
    teacher_id: uuid.UUID
    course_id: uuid.UUID
    date: date
    start_time: time
    end_time: time


@strawberry.input
class SessionUpdateInput:
    date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    status: Optional[str] = None
    teacher_id: Optional[uuid.UUID] = None


@strawberry.input
class StudentAttendanceCreateInput:
    session_id: uuid.UUID
    student_id: uuid.UUID
    status: Optional[AttendanceStatus] = AttendanceStatus.pending
    note: Optional[str] = None


@strawberry.input
class StudentAttendanceUpdateInput:
    status: Optional[str] = None
    note: Optional[str] = None


@strawberry.input
class TeacherAttendanceCreateInput:
    session_id: uuid.UUID
    teacher_id: uuid.UUID
    status: Optional[AttendanceStatus] = AttendanceStatus.pending
    note: Optional[str] = None


@strawberry.input
class TeacherAttendanceUpdateInput:
    status: Optional[str] = None
    note: Optional[str] = None


@strawberry.input
class TaskCreateInput:
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    type: TaskTypeEnum = TaskTypeEnum.quiz
    max_score: Optional[int] = None
    task_link: Optional[str] = None
    status: Optional[TaskStatus] = TaskStatus.active
    course_id: uuid.UUID
    teacher_id: uuid.UUID
    session_id: Optional[uuid.UUID] = None
    quiz_id: Optional[uuid.UUID] = None


@strawberry.input
class TaskUpdateInput:
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[date] = None
    type: Optional[TaskTypeEnum] = TaskTypeEnum.quiz
    max_score: Optional[int] = None
    task_link: Optional[str] = None
    status: Optional[TaskStatus] = TaskStatus.active
    session_id: Optional[uuid.UUID] = None
    quiz_id: Optional[uuid.UUID] = None


@strawberry.input
class TaskSubmissionCreateInput:
    task_id: uuid.UUID
    student_id: uuid.UUID
    submission_link: Optional[str] = None
    answer_text: Optional[str] = None
    score: Optional[int] = None
    feedback: Optional[str] = None
    status: SubmissionStatus = SubmissionStatus.submitted
    is_latest: bool = True


@strawberry.input
class TaskSubmissionUpdateInput:
    submission_link: Optional[str] = None
    answer_text: Optional[str] = None
    score: Optional[int] = None
    feedback: Optional[str] = None
    status: Optional[SubmissionStatus] = None
    is_latest: Optional[bool] = None


# Pagination Types
@strawberry.type
class PaginationInfo:
    """Pagination information"""
    total: int
    page: int
    size: int
    pages: int


@strawberry.type
class EducationCenterListType:
    """Paginated EducationCenter list"""
    items: List[EducationCenterType]
    pagination: PaginationInfo


# Response Types
@strawberry.type
class SuccessResponse:
    """Generic success response"""
    success: bool
    message: str


@strawberry.type
class ErrorResponse:
    """Generic error response"""
    success: bool
    message: str
    errors: Optional[List[str]] = None


# Union types for responses
"""
Note: We rely on Python union types (A | B) directly in resolver annotations, so no explicit
strawberry.union definitions are needed here.
"""