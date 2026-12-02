"""
Autonomous System Administration and Task Orchestration Agent Facade.

Provides backward-compatible re-exports for PC optimization, file sorting, diagnostics, and workflows.
"""

from __future__ import annotations

from veera.agents.pc_cleaner import (
    FILE_CATEGORIES,
    optimize_pc,
    organize_downloads,
)
from veera.agents.pc_workflows import (
    create_project,
    run_deep_diagnostics,
    check_network_speed,
    kill_heavy_processes,
    execute_workflow,
)

__all__ = [
    "FILE_CATEGORIES",
    "optimize_pc",
    "organize_downloads",
    "create_project",
    "run_deep_diagnostics",
    "check_network_speed",
    "kill_heavy_processes",
    "execute_workflow",
]
