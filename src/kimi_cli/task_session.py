"""Task session management for persisting task state across sessions."""

import json
from pathlib import Path

from kimi_cli.utils.logging import logger
from kimi_cli.wire.message import Task, TaskStatus


class TaskSession:
    """任务会话管理 - 持久化任务状态"""

    def __init__(self, session_id: str, sessions_dir: Path):
        """
        Initialize task session.

        Args:
            session_id: Session ID
            sessions_dir: Directory where session files are stored
        """
        self.session_id = session_id
        self.tasks_file = sessions_dir / f"{session_id}_tasks.json"
        self.tasks: dict[str, Task] = {}

    async def load(self) -> bool:
        """
        从文件加载任务状态。

        Returns:
            True if tasks were loaded, False if no tasks file exists
        """
        if not self.tasks_file.exists():
            logger.debug(
                "No tasks file found for session: {session_id}", session_id=self.session_id
            )
            return False

        try:
            data = json.loads(self.tasks_file.read_text(encoding="utf-8"))
            self.tasks = {}
            for task_data in data:
                # 重建 Task 对象，恢复 TaskStatus 枚举
                task = Task(
                    id=task_data["id"],
                    title=task_data["title"],
                    description=task_data["description"],
                    status=TaskStatus[task_data["status"]],  # 从字符串恢复枚举
                    parent_id=task_data.get("parent_id"),
                )
                self.tasks[task.id] = task

            logger.info(
                "Loaded {count} tasks from session: {session_id}",
                count=len(self.tasks),
                session_id=self.session_id,
            )
            return True
        except Exception as e:
            logger.error(f"Failed to load tasks: {e}")
            return False

    async def save(self):
        """保存任务状态到文件"""
        try:
            # 确保目录存在
            self.tasks_file.parent.mkdir(parents=True, exist_ok=True)

            # 序列化任务列表
            data = []
            for task in self.tasks.values():
                data.append(
                    {
                        "id": task.id,
                        "title": task.title,
                        "description": task.description,
                        "status": task.status.name,  # 保存枚举名称
                        "parent_id": task.parent_id,
                    }
                )

            # 写入文件
            self.tasks_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            logger.debug(
                "Saved {count} tasks to session: {session_id}",
                count=len(self.tasks),
                session_id=self.session_id,
            )
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")

    def update_tasks(self, tasks: list[Task]):
        """
        更新任务列表。

        Args:
            tasks: New task list
        """
        self.tasks = {task.id: task for task in tasks}

    def update_task_status(self, task_id: str, status: TaskStatus, message: str = ""):
        """
        更新单个任务状态。

        Args:
            task_id: Task ID
            status: New status
            message: Optional status message (currently not stored in Task)
        """
        if task_id in self.tasks:
            old_task = self.tasks[task_id]
            self.tasks[task_id] = Task(
                id=old_task.id,
                title=old_task.title,
                description=old_task.description,
                status=status,
                parent_id=old_task.parent_id,
            )
            logger.debug(f"Updated task {task_id} to status: {status.value}")
        else:
            logger.warning(f"Task {task_id} not found in session")

    def get_tasks(self) -> list[Task]:
        """
        获取所有任务。

        Returns:
            List of tasks
        """
        return list(self.tasks.values())

    def clear(self):
        """清除所有任务"""
        self.tasks.clear()
        if self.tasks_file.exists():
            self.tasks_file.unlink()
            logger.debug(f"Cleared tasks for session: {self.session_id}")

