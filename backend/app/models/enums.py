import enum


class Stage(str, enum.Enum):
    BEFORE = "课前"
    DURING = "课中"
    CONVERT = "结转"


class EmotionTag(str, enum.Enum):
    CALM = "平和"
    ANXIOUS = "焦虑"
    RESISTANT = "抵触"


class AdminRole(str, enum.Enum):
    ADMIN = "admin"
    OPERATOR = "operator"


class TeacherRole(str, enum.Enum):
    TEACHER = "teacher"
    LEADER = "leader"


class ResolutionStatus(str, enum.Enum):
    RESOLVED = "已解决"
    UNRESOLVED = "未解决"
