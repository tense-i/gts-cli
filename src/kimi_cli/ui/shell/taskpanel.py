"""任务面板组件，用于展示任务列表和状态"""

from rich.panel import Panel
from rich.table import Table

from kimi_cli.utils.logging import logger
from kimi_cli.wire.message import Task, TaskStatus


class TaskPanel:
    """任务面板，显示当前任务列表"""

    def __init__(self):
        self.tasks: dict[str, Task] = {}

    def update_tasks(self, tasks: list[Task]):
        """更新整个任务列表"""
        self.tasks = {task.id: task for task in tasks}

    def update_task_status(self, task_id: str, status: TaskStatus, message: str = ""):
        """更新单个任务状态"""
        if task_id in self.tasks:
            old_task = self.tasks[task_id]
            self.tasks[task_id] = Task(
                id=old_task.id,
                title=old_task.title,
                description=old_task.description,
                status=status,
                parent_id=old_task.parent_id,
            )
            logger.debug(f"Updated task {task_id} to status {status.value}")
        else:
            # 如果task_id不存在，记录警告
            logger.warning(
                f"Task {task_id} not found in panel. Available tasks: {list(self.tasks.keys())}"
            )

    def render(self) -> Panel:
        """渲染任务面板"""
        if not self.tasks:
            return Panel("No tasks", title="📋 Tasks", border_style="blue")

        table = Table(show_header=True, box=None, padding=(0, 1))
        table.add_column("Status", style="cyan", width=14, no_wrap=True)
        table.add_column("Task", style="white")

        # 状态图标和样式映射
        status_display = {
            TaskStatus.PENDING: ("⏳", "pending", "dim"),
            TaskStatus.IN_PROGRESS: ("🔄", "in_progress", "yellow"),
            TaskStatus.COMPLETED: ("✅", "completed", "green"),
            TaskStatus.FAILED: ("❌", "failed", "red"),
            TaskStatus.CANCELLED: ("🚫", "cancelled", "dim"),
        }

        # 按状态排序：进行中 > 待处理 > 已完成 > 失败 > 取消
        status_order = {
            TaskStatus.IN_PROGRESS: 0,
            TaskStatus.PENDING: 1,
            TaskStatus.COMPLETED: 2,
            TaskStatus.FAILED: 3,
            TaskStatus.CANCELLED: 4,
        }

        sorted_tasks = sorted(self.tasks.values(), key=lambda t: status_order[t.status])

        for task in sorted_tasks:
            icon, status_text, style = status_display[task.status]
            status_str = f"{icon} {status_text}"

            # 根据状态调整任务标题的样式
            if task.status == TaskStatus.COMPLETED:
                task_title = f"[dim]{task.title}[/dim]"
            elif task.status == TaskStatus.IN_PROGRESS:
                task_title = f"[bold]{task.title}[/bold]"
            else:
                task_title = task.title

            table.add_row(f"[{style}]{status_str}[/{style}]", task_title)

        # 统计信息
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks.values() if t.status == TaskStatus.COMPLETED)
        in_progress = sum(1 for t in self.tasks.values() if t.status == TaskStatus.IN_PROGRESS)

        title = f"📋 Tasks ({completed}/{total} completed"
        if in_progress > 0:
            title += f", {in_progress} in progress"
        title += ")"

        return Panel(table, title=title, border_style="blue", padding=(0, 1))

