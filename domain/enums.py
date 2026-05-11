from enum import Enum, auto

# Enums for task status and priority levels in the task management system.
class TaskStatus(Enum):
    TODO = auto()
    IN_PROGRESS = auto()
    REVIEW = auto()
    DONE = auto()
    CANCELLED = auto()

# Enums for priority levels of tasks.
class Priority(Enum):
    LOW = auto()
    MEDIUM = auto()
    HIGH = auto()
    CRITICAL = auto()
    

class ExportFormat(Enum):
    CSV = auto()
    JSON = auto()
    XML = auto()
    
