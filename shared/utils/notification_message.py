from typing import Optional, Dict, Any

from shared.enums import NotificationType


def get_notification_message(notification_type: NotificationType, data: Optional[Dict[str, Any]]) -> str:
    data = data or {}

    match notification_type:
        case NotificationType.center_invite:
            # return f"You were invited to join the education center: {data.get('center_name', 'Unknown')}"
            return "Siz o'quv markaziga taklif qilindingiz!"

        case NotificationType.teacher_request:
            # return f"{data.get('teacher_name', 'A teacher')} requested to join your center"
            return "O'qituvchi sizning markazingizga qo'shilmoqchi"

        case NotificationType.center_invite_accepted:
            # return f"{data.get('teacher_name', 'The teacher')} accepted your center invitation"
            return "Sizning taklifingiz qabul qilindi"

        case NotificationType.center_invite_rejected:
            # return f"{data.get('teacher_name', 'The teacher')} rejected your center invitation"
            return "Sizning taklifingiz rad etildi"

        case NotificationType.teacher_request_accepted:
            # return f"Your request to join {data.get('center_name', 'the center')} was accepted"
            return "Sizning so'rovingiz qabul qilindi"

        case NotificationType.teacher_request_rejected:
            # return f"Your request to join {data.get('center_name', 'the center')} was rejected"
            return "Sizning so'rovingiz rad etildi"

        case NotificationType.review:
            # return f"New review from {data.get('reviewer_name', 'a user')} on {data.get('target_name', 'your profile')}"
            return "Yangi sharh"

        case NotificationType.message:
            # return f"New message from {data.get('sender_name', 'someone')}"
            return "Yangi xabar"

        case NotificationType.course_approved:
            # return f"Your course '{data.get('course_name', 'Unnamed')}' was approved"
            return "Kursingiz ma'qullandi"

        case NotificationType.course_rejected:
            # return f"Your course '{data.get('course_name', 'Unnamed')}' was rejected"
            return "Kursingiz ma'qullanmadi"

        case NotificationType.system_alert:
            # return f"📢 System Alert: {data.get('message', '')}"
            return "Sistem xabarnoma"

        case NotificationType.subscription_application:
            center_name = data.get("center_name", "O‘quv markazi")
            return f"{center_name} tomonidan yangi obuna arizasi yuborildi"

        case _:
            # return "You have a new notification"
            return "Sizda yangi bildirishnoma bor"