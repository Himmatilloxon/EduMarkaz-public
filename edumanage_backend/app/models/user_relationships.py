# edumanage_backend/app/models/user_relationships.py
from sqlalchemy.orm import relationship
from shared.app.models.auth.users import User

def attach_edumanage_relationships():
    User.edumanage_admins = relationship(
        "edumanage_backend.app.models.admin.Admin",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.edumanage_education_centers = relationship(
        "edumanage_backend.app.models.education_center.EducationCenter",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.edumanage_teachers = relationship(
        "edumanage_backend.app.models.teacher.Teacher",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.edumanage_students = relationship(
        "edumanage_backend.app.models.student.Student",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.edumanage_courses = relationship(
        "edumanage_backend.app.models.course.Course",
        back_populates="creator",
        lazy="raise",
    )

    User.schedules = relationship(
        "edumanage_backend.app.models.schedule.Schedule",
        back_populates="creator",
        cascade="all, delete-orphan", lazy="raise")