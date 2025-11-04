"""会话模式管理

支持三种模式：
- ask: 纯对话模式，不使用任何工具
- agent: 完整agent模式，可使用所有工具
- planner: 规划模式，强制使用SetTodoList工具进行任务分解
"""

from enum import Enum


class SessionMode(Enum):
    """会话模式"""

    ASK = "ask"  # 纯对话，无工具
    AGENT = "agent"  # 完整agent，所有工具
    PLANNER = "planner"  # 规划模式，只能使用SetTodoList


class SessionModeManager:
    """会话模式管理器"""

    def __init__(self, initial_mode: SessionMode = SessionMode.ASK):
        self._mode = initial_mode

    @property
    def mode(self) -> SessionMode:
        """获取当前模式"""
        return self._mode

    def set_mode(self, mode: SessionMode) -> None:
        """设置模式"""
        self._mode = mode

    def is_ask_mode(self) -> bool:
        """是否是ask模式"""
        return self._mode == SessionMode.ASK

    def is_agent_mode(self) -> bool:
        """是否是agent模式"""
        return self._mode == SessionMode.AGENT

    def is_planner_mode(self) -> bool:
        """是否是planner模式"""
        return self._mode == SessionMode.PLANNER

    def get_allowed_tools(self) -> set[str] | None:
        """
        获取当前模式允许的工具列表
        
        Returns:
            None: 允许所有工具
            set(): 不允许任何工具
            set[str]: 允许的工具名称集合
        """
        if self._mode == SessionMode.ASK:
            return set()  # 不允许任何工具
        elif self._mode == SessionMode.PLANNER:
            return {"SetTodoList", "UpdateTaskStatus"}  # 只允许任务相关工具
        else:  # AGENT
            return None  # 允许所有工具

    def get_mode_description(self) -> str:
        """获取模式描述"""
        descriptions = {
            SessionMode.ASK: "💬 Ask Mode (no tools, conversation only)",
            SessionMode.AGENT: "🤖 Agent Mode (full tools available)",
            SessionMode.PLANNER: "📋 Planner Mode (task planning with SetTodoList)",
        }
        return descriptions[self._mode]

