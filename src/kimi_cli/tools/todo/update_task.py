from typing import Literal, override

from kosong.tooling import CallableTool2, ToolOk, ToolReturnType
from pydantic import BaseModel, Field

from kimi_cli.soul import wire_send
from kimi_cli.wire.message import TaskStatus, TaskStatusUpdate


class Params(BaseModel):
    task_id: str = Field(
        description="The exact task ID (e.g., 'task_a30d81f1') from the SetTodoList output. DO NOT use simple numbers like '1' or '2'."
    )
    status: Literal["pending", "in_progress", "completed", "failed", "cancelled"] = Field(
        description="The new status of the task"
    )
    message: str = Field(
        default="", description="Optional status message (e.g., error details for failed tasks)"
    )


class UpdateTaskStatus(CallableTool2[Params]):
    name: str = "UpdateTaskStatus"
    description: str = """Update the status of a specific task in the task list.

IMPORTANT: Use the exact task_id from SetTodoList output (e.g., 'task_a30d81f1'), NOT simple numbers.

Use this tool to mark tasks as:
- pending: Task is waiting to be started
- in_progress: Task is currently being worked on  
- completed: Task has been successfully finished
- failed: Task encountered an error and cannot be completed
- cancelled: Task was cancelled or skipped

When marking a task as 'completed', make sure you have actually finished all the work for that task.
When marking as 'failed', provide an error message explaining what went wrong.

Example: UpdateTaskStatus(task_id='task_a30d81f1', status='completed')"""
    params: type[Params] = Params

    @override
    async def __call__(self, params: Params) -> ToolReturnType:
        # 状态映射
        status_enum = TaskStatus[params.status.upper().replace("-", "_")]

        # 发送状态更新到 Wire
        wire_send(
            TaskStatusUpdate(task_id=params.task_id, status=status_enum, message=params.message)
        )

        status_msg = f"Task {params.task_id} updated to {params.status}"
        if params.message:
            status_msg += f": {params.message}"

        return ToolOk(output=status_msg, brief=f"Task updated to {params.status}")

