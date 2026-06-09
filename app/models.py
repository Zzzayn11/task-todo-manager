"""数据模型定义"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class TimelineLog:
    """时间线日志模型"""
    id: Optional[int] = None
    task_id: int = 0
    content: str = ""
    log_type: str = "note"  # progress / problem / solution / note
    created_at: str = ""

    @staticmethod
    def from_row(row: dict) -> "TimelineLog":
        return TimelineLog(
            id=row["id"],
            task_id=row["task_id"],
            content=row["content"],
            log_type=row["log_type"],
            created_at=row["created_at"],
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "content": self.content,
            "log_type": self.log_type,
            "created_at": self.created_at,
        }


@dataclass
class Task:
    """任务数据模型"""
    id: Optional[int] = None
    title: str = ""
    category: str = "work"      # work / life
    priority: str = "medium"    # high / medium / low
    status: str = "pending"     # pending / in_progress / completed
    due_date: str = ""
    reminder_enabled: bool = False
    reminder_time: str = ""
    notes: str = ""
    is_complex: bool = False
    recurrence: str = ""            # '' / 'daily' / 'weekly' / 'monthly'
    recurrence_end_date: str = ""   # 周期结束日期
    created_at: str = ""
    updated_at: str = ""
    completed_at: str = ""

    @staticmethod
    def from_row(row: dict) -> "Task":
        return Task(
            id=row["id"],
            title=row["title"],
            category=row["category"],
            priority=row["priority"],
            status=row["status"],
            due_date=row.get("due_date", ""),
            reminder_enabled=bool(row.get("reminder_enabled", 0)),
            reminder_time=row.get("reminder_time", ""),
            notes=row.get("notes", ""),
            is_complex=bool(row.get("is_complex", 0)),
            recurrence=row.get("recurrence", ""),
            recurrence_end_date=row.get("recurrence_end_date", ""),
            created_at=row.get("created_at", ""),
            updated_at=row.get("updated_at", ""),
            completed_at=row.get("completed_at", ""),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
            "due_date": self.due_date,
            "reminder_enabled": 1 if self.reminder_enabled else 0,
            "reminder_time": self.reminder_time,
            "notes": self.notes,
            "is_complex": 1 if self.is_complex else 0,
            "recurrence": self.recurrence,
            "recurrence_end_date": self.recurrence_end_date,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "completed_at": self.completed_at,
        }
