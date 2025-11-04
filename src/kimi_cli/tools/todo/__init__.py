import uuid
from pathlib import Path
from typing import Literal, override

from kosong.tooling import CallableTool2, ToolOk, ToolReturnType
from pydantic import BaseModel, Field

from kimi_cli.soul import wire_send
from kimi_cli.wire.message import Task, TaskListUpdate, TaskStatus

from .update_task import UpdateTaskStatus

__all__ = ["SetTodoList", "UpdateTaskStatus"]


class Todo(BaseModel):
    title: str = Field(description="The title of the todo", min_length=1)
    status: Literal["pending", "in_progress", "completed"] = Field(
        description="The status of the todo: pending (not started), in_progress (currently working), completed (finished)"
    )
    id: str | None = Field(
        default=None,
        description="Optional task ID. If provided, will be used as the task ID. If not provided, a UUID will be generated automatically."
    )


class Params(BaseModel):
    todos: list[Todo] = Field(description="The updated todo list")


class SetTodoList(CallableTool2[Params]):
    name: str = "SetTodoList"
    description: str = (Path(__file__).parent / "set_todo_list.md").read_text(encoding="utf-8")
    params: type[Params] = Params

    @override
    async def __call__(self, params: Params) -> ToolReturnType:
        # 状态映射：将工具参数状态转换为TaskStatus枚举
        status_mapping = {
            "pending": TaskStatus.PENDING,
            "in_progress": TaskStatus.IN_PROGRESS,
            "completed": TaskStatus.COMPLETED,
        }


        # 生成任务列表
        tasks = []
        for todo in params.todos:
            # 如果LLM提供了id，使用它；否则生成UUID
            if todo.id:
                task_id = todo.id if todo.id.startswith("task_") else f"task_{todo.id}"
            else:
                task_id = f"task_{uuid.uuid4().hex[:8]}"
            
            task = Task(
                id=task_id,
                title=todo.title,
                description="",  # 当前版本没有description字段
                status=status_mapping[todo.status],
                parent_id=None,
            )
            tasks.append(task)

        # 发送到 Wire，让 UI 能接收
        wire_send(TaskListUpdate(tasks=tasks))

        # 原有的文本输出（给 LLM 看），包含 task_id
        rendered = ""
        for task in tasks:
            rendered += f"- [{task.id}] {task.title} [{task.status.value}]\n"

        return ToolOk(output=rendered)
