"""
morning_routine.py
~~~~~~~~~~~~~~~~~~

Daily morning briefing plugin for Friday / Veera Voice Assistant.
"""

from __future__ import annotations

from veera.utils.plugin_manager import FridayPlugin
from veera.services.live_services import get_live_weather, get_top_news
from veera.state.memory import get_memory
from veera.services.scheduler import get_scheduler


class MorningRoutinePlugin(FridayPlugin):
    """Generates an executive morning briefing covering weather, news, and tasks."""

    name: str = "Morning Routine"
    description: str = "Briefs the Boss with daily weather, top news headlines, and pending agenda items."
    triggers: list[str] = ["good morning", "subah bakhair", "morning routine", "subah ho gayi"]

    def execute(self, command: str) -> str:
        """Executes the morning briefing sequence.

        Args:
            command: The triggering voice or text command.

        Returns:
            str: Verbal briefing text for speech synthesis.
        """
        mem = get_memory()
        sched = get_scheduler()

        # 1. User city from memory
        city = mem.recall_fact("city") or "Lahore"
        weather_info = get_live_weather(city)

        # 2. Top news headlines
        news_info = get_top_news(2)

        # 3. Pending todo items
        pending_count = len([t for t in sched.todos if not t.get("done")])
        todos_msg = (
            f"You have {pending_count} pending task(s) on your agenda today."
            if pending_count > 0
            else "Your todo list is clear today."
        )

        return (
            f"Good morning Boss! {weather_info}. {todos_msg} "
            f"Here are the top headlines: {news_info}. Have a productive day!"
        )
