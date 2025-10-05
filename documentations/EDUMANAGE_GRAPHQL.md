# EduManage GraphQL API

Path: `/graphql/edumanage`

## Context
- Injected per request: `{ db: AsyncSession, current_user: User }`

## Types (high-level)
- EducationCenterType, TeacherType, StudentType, CourseType, GroupType
- SuccessResponse, ErrorResponse

## Queries
- `educationCenter(centerId: UUID!): EducationCenterType`
- `educationCenters(page: Int = 1, size: Int = 20, search: String, region: String): EducationCenterListType`
- `myEducationCenter: EducationCenterType`
- `teacher(teacherId: UUID!): TeacherType`
- `teachers(page: Int = 1, size: Int = 20): [TeacherType!]!`
- `centerTeachers(centerId: UUID!, page: Int = 1, size: Int = 20): [TeacherType!]!`
- `student(studentId: UUID!): StudentType`
- `students(page: Int = 1, size: Int = 20): [StudentType!]!`
- `centerStudents(centerId: UUID!, page: Int = 1, size: Int = 20): [StudentType!]!`
- `course(courseId: UUID!): CourseType`
- `courses(page: Int = 1, size: Int = 20): [CourseType!]!`
- `group(groupId: UUID!): GroupType`
- `courseGroups(courseId: UUID!, page: Int = 1, size: Int = 20): [GroupType!]!`

## Mutations
- `createEducationCenter(input: EducationCenterCreateInput!): EducationCenterType | ErrorResponse`
- `updateEducationCenter(centerId: UUID!, input: EducationCenterUpdateInput!): EducationCenterType | ErrorResponse`
- `deleteEducationCenter(centerId: UUID!): SuccessResponse | ErrorResponse`
- `addTeacherToCenter(centerId: UUID!, teacherId: UUID!): SuccessResponse | ErrorResponse`
- `removeTeacherFromCenter(centerId: UUID!, teacherId: UUID!): SuccessResponse | ErrorResponse`
- `addStudentToCenter(centerId: UUID!, studentId: UUID!): SuccessResponse | ErrorResponse`
- `removeStudentFromCenter(centerId: UUID!, studentId: UUID!): SuccessResponse | ErrorResponse`
- `createTeacher(input: TeacherCreate!): TeacherType | ErrorResponse`
- `updateTeacher(teacherId: UUID!, input: TeacherUpdate!): TeacherType | ErrorResponse`
- `deleteTeacher(teacherId: UUID!): SuccessResponse | ErrorResponse`
- `createStudent(input: StudentCreate!): StudentType | ErrorResponse`
- `updateStudent(studentId: UUID!, input: StudentUpdate!): StudentType | ErrorResponse`
- `deleteStudent(studentId: UUID!): SuccessResponse | ErrorResponse`
- `createCourse(input: CourseCreate!): CourseType | ErrorResponse`
- `updateCourse(courseId: UUID!, input: CourseUpdate!): CourseType | ErrorResponse`
- `deleteCourse(courseId: UUID!): SuccessResponse | ErrorResponse`
- `createGroup(input: GroupCreate!): GroupType | ErrorResponse`
- `updateGroup(groupId: UUID!, input: GroupUpdate!): GroupType | ErrorResponse`
- `deleteGroup(groupId: UUID!): SuccessResponse | ErrorResponse`

## Notes
- IDs for `Teacher` and `Student` equal `auth_app.users.id` by design.
- Center ownership is enforced for center mutations.
- Pagination is simple page/size; can extend to include total in list queries later.
