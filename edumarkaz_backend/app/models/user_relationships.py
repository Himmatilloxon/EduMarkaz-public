# edumarkaz_backend/app/models/user_relationships.py
from sqlalchemy.orm import relationship
from shared.app.models.auth.users import User

def attach_edumarkaz_relationships():
    User.admins = relationship(
        "edumarkaz_backend.app.models.admin.Admin",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.achievements = relationship(
        "edumarkaz_backend.app.models.achievement.Achievement",
        back_populates="user",
        cascade="all, delete-orphan",
        foreign_keys="Achievement.user_id",
        lazy="raise",
    )
    User.education_centers = relationship(
        "edumarkaz_backend.app.models.education_center.EducationCenter",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.teachers = relationship(
        "edumarkaz_backend.app.models.teacher.Teacher",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.parents = relationship(
        "edumarkaz_backend.app.models.parent.Parent",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.students = relationship(
        "edumarkaz_backend.app.models.student.Student",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.courses = relationship(
        "edumarkaz_backend.app.models.course.Course",
        back_populates="creator",
        lazy="raise",
    )

    User.following = relationship(
        "edumarkaz_backend.app.models.follow.Follow",
        back_populates="follower",
        foreign_keys="Follow.follower_id",
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.followers = relationship(
        "edumarkaz_backend.app.models.follow.Follow",
        back_populates="followed",
        foreign_keys="Follow.followed_id",
        cascade="all, delete-orphan",
        lazy="raise",
    )

    User.likes = relationship(
        "edumarkaz_backend.app.models.like.Like",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    User.saved = relationship(
        "edumarkaz_backend.app.models.saved.Saved",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    User.reviews = relationship(
        "edumarkaz_backend.app.models.review.Review",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )

    User.sent_notifications = relationship(
        "edumarkaz_backend.app.models.notification.Notification",
        back_populates="sender",
        foreign_keys="Notification.sender_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    User.received_notifications = relationship(
        "edumarkaz_backend.app.models.notification.Notification",
        back_populates="recipient",
        foreign_keys="Notification.recipient_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )

    User.enrollments = relationship(
        "edumarkaz_backend.app.models.course_enrollment.CourseEnrollment",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="raise",
    )

    # Chat
    User.chats_user1 = relationship(
        "edumarkaz_backend.app.models.chat_models.chat.Chat",
        back_populates="user1",
        foreign_keys="Chat.user1_id",
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.chats_user2 = relationship(
        "edumarkaz_backend.app.models.chat_models.chat.Chat",
        back_populates="user2",
        foreign_keys="Chat.user2_id",
        cascade="all, delete-orphan",
        lazy="raise",
    )

    User.sent_messages = relationship(
        "edumarkaz_backend.app.models.chat_models.message.Message",
        back_populates="sender",
        foreign_keys="Message.sender_id",
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.received_messages = relationship(
        "edumarkaz_backend.app.models.chat_models.message.Message",
        back_populates="recipient",
        foreign_keys="Message.recipient_id",
        cascade="all, delete-orphan",
        lazy="raise",
    )

    # Files
    User.files = relationship(
        "edumarkaz_backend.app.models.file.FileUpload",
        back_populates="uploaded_by",
        cascade="all, delete",
        lazy="raise",
    )