import strawberry
from strawberry.fastapi import GraphQLRouter
from strawberry.schema.config import StrawberryConfig

from edumanage_backend.app.resolvers.student_attendance import StudentAttendanceResolvers
from edumanage_backend.app.resolvers.teacher_attendance import TeacherAttendanceResolvers
from shared.extensions.debug_ext import LogListReturns

from edumanage_backend.app.resolvers.auth import AuthResolvers
from edumanage_backend.app.resolvers.education_center import EducationCenterResolvers
from edumanage_backend.app.resolvers.teacher import TeacherResolvers
from edumanage_backend.app.resolvers.student import StudentResolvers
from edumanage_backend.app.resolvers.course import CourseResolvers
from edumanage_backend.app.resolvers.group import GroupResolvers


@strawberry.type
class Query:
    """Main GraphQL Query type"""
    education_center = EducationCenterResolvers.education_center
    education_centers = EducationCenterResolvers.education_centers
    my_education_center = EducationCenterResolvers.my_education_center
    teacher = TeacherResolvers.teacher
    teachers = TeacherResolvers.teachers
    center_teachers = TeacherResolvers.center_teachers
    student = StudentResolvers.student
    students = StudentResolvers.students
    center_students = StudentResolvers.center_students
    course = CourseResolvers.course
    courses = CourseResolvers.courses
    group = GroupResolvers.group
    course_groups = GroupResolvers.course_groups
    student_attendance = StudentAttendanceResolvers.student_attendance
    student_attendances = StudentAttendanceResolvers.student_attendances
    teacher_attendance = TeacherAttendanceResolvers.teacher_attendance
    teacher_attendances = TeacherAttendanceResolvers.teacher_attendances


@strawberry.type
class Mutation:
    """Main GraphQL Mutation type"""
    send_sms = AuthResolvers.send_sms
    validate_code = AuthResolvers.validate_code
    check_username = AuthResolvers.check_username
    register_user = AuthResolvers.register_user
    login = AuthResolvers.login
    create_education_center = EducationCenterResolvers.create_education_center
    update_education_center = EducationCenterResolvers.update_education_center
    delete_education_center = EducationCenterResolvers.delete_education_center
    add_teacher_to_center = EducationCenterResolvers.add_teacher_to_center
    remove_teacher_from_center = EducationCenterResolvers.remove_teacher_from_center
    add_student_to_center = EducationCenterResolvers.add_student_to_center
    remove_student_from_center = EducationCenterResolvers.remove_student_from_center
    create_teacher = TeacherResolvers.create_teacher
    update_teacher = TeacherResolvers.update_teacher
    delete_teacher = TeacherResolvers.delete_teacher
    create_student = StudentResolvers.create_student
    update_student = StudentResolvers.update_student
    delete_student = StudentResolvers.delete_student
    create_course = CourseResolvers.create_course
    update_course = CourseResolvers.update_course
    delete_course = CourseResolvers.delete_course
    create_group = GroupResolvers.create_group
    update_group = GroupResolvers.update_group
    delete_group = GroupResolvers.delete_group
    create_student_attendance = StudentAttendanceResolvers.create_student_attendance
    update_student_attendance = StudentAttendanceResolvers.update_student_attendance
    delete_student_attendance = StudentAttendanceResolvers.delete_student_attendance
    create_teacher_attendance = TeacherAttendanceResolvers.create_teacher_attendance
    update_teacher_attendance = TeacherAttendanceResolvers.update_teacher_attendance
    delete_teacher_attendance = TeacherAttendanceResolvers.delete_teacher_attendance


SCHEMA_CONFIG = StrawberryConfig(auto_camel_case=False)

# Create the schema
schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    config=SCHEMA_CONFIG,
    extensions=[LogListReturns],
)

# Create the GraphQL router
def create_graphql_router() -> GraphQLRouter:
    """Create GraphQL router for EduManage"""
    return GraphQLRouter(
        schema=schema,
        path="/graphql/edumanage"
    )
