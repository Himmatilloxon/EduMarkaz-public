import enum

class UserType(str, enum.Enum):
    education_center = "education_center"
    teacher = "teacher"
    student = "student"
    parent = "parent"
    admin = "admin"

class UserStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    suspended = "suspended"
    banned = "banned"

class CourseStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    deleted = "deleted"

class CourseCategoryType(str, enum.Enum):
    undefined = "undefined"
    all = "all"
    regularSubject = "regularSubject"
    science = "science"
    art = "art"
    exact = "exact"
    language = "language"
    music = "music"
    sport = "sport"
    examPreparation = "examPreparation"
    schoolPreparation = "schoolPreparation"

class CourseGradeType(str, enum.Enum):
    undefined = "undefined"
    first = "01"
    second = "02"
    third = "03"
    fourth = "04"
    fifth = "05"
    sixth = "06"
    seventh = "07"
    eighth = "08"
    ninth = "09"
    tenth = "10"
    eleventh = "11"

class SortBy(str, enum.Enum):
    relevance = "relevance"
    views = "views"
    rating = "rating"
    priceAsc = "priceAsc"
    priceDesc = "priceDesc"
    newest = "newest"
    popularity = "popularity"
    rscore = "rscore"

class UzbRegions(str, enum.Enum):
    all = "all"
    unknown = "unknown"
    tashkentCity = "tashkentCity"
    tashkent = "tashkent"
    andijan ="andijan"
    namangan ="namangan"
    fergana = "fergana"
    samarkand = "samarkand"
    bukhara = "bukhara"
    khorezm = "khorezm"
    navoi = "navoi"
    jizzakh = "jizzakh"
    syrdarya = "syrdarya"
    surkhandarya = "surkhandarya"
    kashkadarya = "kashkadarya"
    karakalpakstan ="karakalpakstan"

class ReviewTargetType(str, enum.Enum):
    course = "course"
    teacher = "teacher"
    center = "center"

class LikeTargetType(str, enum.Enum):
    course = "course"
    teacher = "teacher"
    center = "center"

class SavedTargetType(str, enum.Enum):
    course = "course"
    teacher = "teacher"
    center = "center"

class SponsoredTargetType(str, enum.Enum):
    course = "course"
    teacher = "teacher"
    center = "center"
    unknown = "unknown"

class AdStatus(str, enum.Enum):
    pending = "pending"
    active = "active"
    expired = "expired"

class AdSource(str, enum.Enum):
    internal = "internal"
    external = "external"

class SponsoredTagType(str, enum.Enum):
    premium = "premium"
    vip = "vip"
    limited = "limited"
    free = "free"
    gift = "gift"
    new = "new"
    discount = "discount"
    featured = "featured"
    trending = "trending"
    popular = "popular"
    best_seller = "best_seller"
    recommended = "recommended"

class NotificationType(str, enum.Enum):
    center_invite = "center_invite"               # A center invites a teacher
    teacher_request = "teacher_request"           # A teacher wants to join a center

    center_invite_accepted = "center_invite_accepted"   # Teacher accepted center invite
    center_invite_rejected = "center_invite_rejected"   # Teacher rejected center invite

    teacher_request_accepted = "teacher_request_accepted"  # Center accepted teacher's request
    teacher_request_rejected = "teacher_request_rejected"  # Center rejected teacher's request

    review = "review"                             # Someone reviewed your course/center/teacher
    message = "message"                           # Direct message or announcement
    course_approved = "course_approved"           # Admin approved a course
    course_rejected = "course_rejected"           # Admin rejected a course
    system_alert = "system_alert"     # System-level messages (maintenance, etc.)

    subscription_application = "subscription_application"
    course_enrollment = "course_enrollment"


class NotificationAudience(str, enum.Enum):
    user = "user"
    admin = "admin"
    all = "all"


class AchievementStatus(str, enum.Enum):
    unverified = "unverified"
    verified = "verified"
    inprogress = "inprogress"
    declined = "declined"


class IssuerType(str, enum.Enum):
    undefined = "undefined"

    # Language
    ielts = "ielts"
    cefr = "cefr"
    toefl = "toefl"
    otherLanguageCert = "otherLanguageCert"

    # Academic / School Subjects
    dtm = "dtm"
    nationalCertificate = "nationalCertificate"
    schoolAdmission = "schoolAdmission"
    internalTest = "internalTest"

    # Math / Science
    mathOlympiad = "mathOlympiad"
    scienceOlympiad = "scienceOlympiad"
    stemCompetition = "stemCompetition"

    # Programming / IT
    codingOlympiad = "codingOlympiad"
    hackathon = "hackathon"
    industryCertificate = "industryCertificate"
    projectPortfolio = "projectPortfolio"

    # Art / Music / Soft Skills
    competitionAward = "competitionAward"
    performanceEvaluation = "performanceEvaluation"
    videoPortfolio = "videoPortfolio"
    judgeVerified = "judgeVerified"

    # General
    parentFeedback = "parentFeedback"
    teacherReference = "teacherReference"
    noVerification = "noVerification"

class FileTargetType(str, enum.Enum):
    education_center = "education_center"
    teacher = "teacher"
    student = "student"
    parent = "parent"
    admin = "admin"
    course = "course"
    achievement = "achievement"
    sponsored = "sponsored"
    quiz = "eduquiz"
    question = "question"

class WeekDays(str, enum.Enum):
    mon = "mon"
    tue = "tue"
    wed = "wed"
    thurs = "thurs"
    fri = "fri"
    sat = "sat"
    sun = "sun"

class CenterBillingMode(str, enum.Enum):
    subscription = "subscription"
    commission = "commission"

class SubscriptionPlan(enum.Enum):
    standard = "standard"
    annual = "annual"
    no_srm = "no_srm"

class PaymentStatus(str, enum.Enum):
    success = "success"
    failed = "failed"
    refunded = "refunded"
    pending = "pending"

class EnrollmentStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    canceled = "canceled"
    completed = "completed"

class PlatformType(str, enum.Enum):
    android = "android"
    ios = "ios"
    windows = "windows"
    mac = "mac"

class GroupStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"

class ScheduleStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"

class SessionStatus(enum.Enum):
    planned = "planned"       # created but not started yet
    ongoing = "ongoing"       # currently happening
    completed = "completed"   # finished successfully
    cancelled = "cancelled"   # cancelled before start or midway
    postponed = "postponed"   # rescheduled to another date

class AttendanceStatus(enum.Enum):
    pending = "pending"   # not yet marked
    present = "present"   # attended
    absent = "absent"     # didn’t attend
    late = "late"         # attended but late
    excused = "excused"   # absent with reason (e.g., medical)

class TaskType(enum.Enum):
    assignment = "assignment"
    quiz = "quiz"
    exam = "exam"
    project = "project"
    other = "other"

class TaskStatus(enum.Enum):
    active = "active"
    archived = "archived"
    deleted = "deleted"

class SubmissionStatus(enum.Enum):
    submitted = "submitted"
    late = "late"
    graded = "graded"
    resubmitted = "resubmitted"