"""业务逻辑层 - 封装所有任务管理操作"""
from datetime import datetime
from typing import List, Optional

from app.database import get_connection
from app.models import Task, TimelineLog


class TaskManager:
    """任务管理器：封装所有业务逻辑"""

    # ── 任务 CRUD ────────────────────────────────────────

    def create_task(
        self,
        title: str,
        category: str = "work",
        priority: str = "medium",
        due_date: str = "",
        reminder_enabled: bool = False,
        reminder_time: str = "",
        notes: str = "",
        is_complex: bool = False,
        recurrence: str = "",
        recurrence_end_date: str = "",
    ) -> Task:
        """创建新任务"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (title, category, priority, due_date,
                               reminder_enabled, reminder_time, notes,
                               is_complex, recurrence, recurrence_end_date,
                               created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (title, category, priority, due_date,
             1 if reminder_enabled else 0, reminder_time, notes,
             1 if is_complex else 0, recurrence, recurrence_end_date,
              now, now),
        )
        conn.commit()
        task_id = cursor.lastrowid
        conn.close()
        return self.get_task_by_id(task_id)

    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        """更新任务字段"""
        task = self.get_task_by_id(task_id)
        if task is None:
            return None

        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        # 处理特殊字段转换
        if "reminder_enabled" in kwargs:
            kwargs["reminder_enabled"] = 1 if kwargs["reminder_enabled"] else 0
        if "is_complex" in kwargs:
            kwargs["is_complex"] = 1 if kwargs["is_complex"] else 0
        if kwargs.get("status") == "completed" and task.status != "completed":
            kwargs["completed_at"] = now

        kwargs["updated_at"] = now

        # 构建 SET 子句
        allowed_fields = [
            "title", "category", "priority", "status", "due_date",
            "reminder_enabled", "reminder_time", "notes", "is_complex",
            "recurrence", "recurrence_end_date",
            "updated_at", "completed_at",
        ]
        set_parts = []
        values = []
        for key, value in kwargs.items():
            if key in allowed_fields:
                set_parts.append(f"{key} = ?")
                values.append(value)

        if not set_parts:
            return task

        values.append(task_id)
        conn = get_connection()
        conn.execute(
            f"UPDATE tasks SET {', '.join(set_parts)} WHERE id = ?",
            values,
        )
        conn.commit()
        conn.close()
        return self.get_task_by_id(task_id)

    def delete_task(self, task_id: int) -> bool:
        """删除任务（级联删除关联日志）"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """获取单个任务"""
        conn = get_connection()
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        conn.close()
        if row is None:
            return None
        return Task.from_row(dict(row))

    def get_all_tasks(
        self,
        category_filter: str = "all",
        status_filter: str = "all",
        date_range: str = "all",
        sort_by: str = "created_at",
    ) -> List[Task]:
        """获取任务列表，支持筛选与排序

        date_range: 'all' / 'this_week' / 'this_month'
        """
        from datetime import timedelta

        conn = get_connection()
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []

        if category_filter != "all":
            query += " AND category = ?"
            params.append(category_filter)

        if status_filter == "active":
            query += " AND status != 'completed'"
        elif status_filter == "completed":
            query += " AND status = 'completed'"

        # 时间范围筛选
        now = datetime.now()
        if date_range == "this_week":
            monday = now - timedelta(days=now.weekday())
            monday = monday.replace(hour=0, minute=0, second=0)
            sunday = monday + timedelta(days=6, hours=23, minutes=59, seconds=59)
            query += " AND due_date != '' AND due_date >= ? AND due_date <= ?"
            params.extend([monday.isoformat(), sunday.isoformat()])
        elif date_range == "this_month":
            first_day = now.replace(day=1, hour=0, minute=0, second=0)
            if now.month == 12:
                last_day = now.replace(year=now.year+1, month=1, day=1) - timedelta(seconds=1)
            else:
                last_day = now.replace(month=now.month+1, day=1) - timedelta(seconds=1)
            query += " AND due_date != '' AND due_date >= ? AND due_date <= ?"
            params.extend([first_day.isoformat(), last_day.isoformat()])

        # 排序：未完成的排前面，再按创建时间倒序
        query += " ORDER BY CASE WHEN status = 'completed' THEN 1 ELSE 0 END, created_at DESC"

        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [Task.from_row(dict(r)) for r in rows]

    def search_tasks(self, keyword: str) -> List[Task]:
        """搜索任务（标题模糊匹配）"""
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM tasks WHERE title LIKE ? ORDER BY created_at DESC",
            (f"%{keyword}%",),
        ).fetchall()
        conn.close()
        return [Task.from_row(dict(r)) for r in rows]

    # ── 时间线日志 ──────────────────────────────────────

    def add_timeline_log(self, task_id: int, content: str, log_type: str = "progress") -> Optional[TimelineLog]:
        """添加时间线日志"""
        task = self.get_task_by_id(task_id)
        if task is None:
            return None

        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO timeline_logs (task_id, content, log_type, created_at) VALUES (?, ?, ?, ?)",
            (task_id, content, log_type, now),
        )
        conn.commit()
        log_id = cursor.lastrowid
        conn.close()

        return TimelineLog(
            id=log_id, task_id=task_id, content=content,
            log_type=log_type, created_at=now,
        )

    def get_timeline_logs(self, task_id: int) -> List[TimelineLog]:
        """获取任务的所有时间线日志（时间倒序）"""
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM timeline_logs WHERE task_id = ? ORDER BY created_at DESC",
            (task_id,),
        ).fetchall()
        conn.close()
        return [TimelineLog.from_row(dict(r)) for r in rows]

    def delete_timeline_log(self, log_id: int) -> bool:
        """删除单条时间线日志"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM timeline_logs WHERE id = ?", (log_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    # ── 提醒 ────────────────────────────────────────────

    def get_due_reminders(self) -> List[Task]:
        """获取到期且未提醒过的任务"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT * FROM tasks
            WHERE reminder_enabled = 1
              AND status != 'completed'
              AND reminder_time != ''
              AND reminder_time <= ?
            """,
            (now,),
        ).fetchall()
        conn.close()
        return [Task.from_row(dict(r)) for r in rows]

    # ── 周期性任务 ──────────────────────────────────────

    RECURRENCE_LABELS = {"daily": "每天", "weekly": "每周", "monthly": "每月"}

    def calculate_next_occurrence(self, task: Task) -> str:
        """根据周期类型计算下一次截止日期"""
        from datetime import timedelta
        if not task.recurrence or not task.due_date:
            return ""
        try:
            current_due = datetime.fromisoformat(task.due_date)
        except ValueError:
            return ""

        if task.recurrence == "daily":
            next_due = current_due + timedelta(days=1)
        elif task.recurrence == "weekly":
            next_due = current_due + timedelta(weeks=1)
        elif task.recurrence == "monthly":
            # 下个月同一天
            month = current_due.month + 1
            year = current_due.year
            if month > 12:
                month = 1
                year += 1
            day = min(current_due.day, 28)
            next_due = current_due.replace(year=year, month=month, day=day)
        else:
            return ""

        # 检查是否超过结束日期
        if task.recurrence_end_date:
            try:
                end_date = datetime.fromisoformat(task.recurrence_end_date)
                if next_due > end_date:
                    return ""
            except ValueError:
                pass

        return next_due.isoformat()

    def complete_recurring_task(self, task_id: int) -> Optional[Task]:
        """完成周期性任务：完成当前 + 创建下一个周期任务"""
        task = self.get_task_by_id(task_id)
        if task is None:
            return None

        # 先完成当前任务
        self.update_task(task_id, status="completed")

        # 如果是周期任务，创建下一个
        if task.recurrence:
            next_due = self.calculate_next_occurrence(task)
            if next_due:
                # 更新提醒时间（相对于新截止日期）
                new_reminder_time = ""
                if task.reminder_enabled and task.reminder_time:
                    try:
                        old_reminder = datetime.fromisoformat(task.reminder_time)
                        old_due = datetime.fromisoformat(task.due_date) if task.due_date else None
                        if old_due:
                            # 保持相同的提醒偏移量
                            offset = old_due - old_reminder
                            new_due_dt = datetime.fromisoformat(next_due)
                            new_reminder = new_due_dt - offset
                            new_reminder_time = new_reminder.isoformat()
                    except ValueError:
                        pass

                return self.create_task(
                    title=task.title,
                    category=task.category,
                    priority=task.priority,
                    due_date=next_due,
                    reminder_enabled=task.reminder_enabled,
                    reminder_time=new_reminder_time,
                    notes=task.notes,
                    is_complex=task.is_complex,
                    recurrence=task.recurrence,
                    recurrence_end_date=task.recurrence_end_date,
                )
        return None

    # ── 统计 ────────────────────────────────────────────

    def get_task_counts(self) -> dict:
        """获取任务统计"""
        conn = get_connection()
        total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        active = conn.execute("SELECT COUNT(*) FROM tasks WHERE status != 'completed'").fetchone()[0]
        completed = conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 'completed'").fetchone()[0]
        conn.close()
        return {"total": total, "active": active, "completed": completed}


# 全局单例
manager = TaskManager()
