from datetime import timedelta
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from edumanage_backend.app.models.course import Course
from edumanage_backend.app.models.schedule import Schedule
from edumanage_backend.app.models.session import Session
from shared.enums import SessionStatus
import uuid


async def generate_sessions_for_course(db: AsyncSession, course: Course, schedules: List[Schedule]):
    """
    Generate sessions for a course between start_date and end_date
    based on its schedules.
    """
    if not course.start_date or not course.end_date:
        raise ValueError("Course must have start_date and end_date")

    day = course.start_date
    created_sessions = []

    while day <= course.end_date:
        weekday = day.strftime("%a").lower()  # e.g., 'mon'
        for schedule in schedules:
            if schedule.day_of_week.value == weekday:
                session = Session(
                    id=uuid.uuid4(),
                    schedule_id=schedule.id,
                    group_id=schedule.group_id,
                    teacher_id=schedule.teacher_id,
                    course_id=course.id,
                    date=day,
                    start_time=schedule.start_time,
                    end_time=schedule.end_time,
                    status=SessionStatus.planned,
                )
                db.add(session)
                created_sessions.append(session)
        day += timedelta(days=1)

    await db.commit()
    return created_sessions
