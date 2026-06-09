"""后台提醒检查线程"""
from PyQt6.QtCore import QThread, pyqtSignal


class ReminderWorker(QThread):
    """后台线程：定期检查到期任务提醒"""

    reminder_triggered = pyqtSignal(int, str)  # task_id, task_title

    def __init__(self, task_manager, interval_ms: int = 30000):
        super().__init__()
        self.task_manager = task_manager
        self.interval = interval_ms
        self._running = True
        self._reminded_ids = set()

    def run(self):
        """线程主循环"""
        while self._running:
            due_tasks = self.task_manager.get_due_reminders()
            for task in due_tasks:
                if task.id not in self._reminded_ids:
                    self._reminded_ids.add(task.id)
                    self.reminder_triggered.emit(task.id, task.title)
            self.sleep(self.interval // 1000)

    def stop(self):
        """停止线程"""
        self._running = False
        self.wait(2000)
