from typing import List, Dict, Any
from enum import IntEnum

class VolatilityStage(IntEnum):
    """
    Algorithm 3.13: Order of Volatility (10 Stages)
    Evidence collected from most volatile to least volatile.
    """
    STAGE_1_LIVE_MEMORY = 1         # RAM, active memory, live injections
    STAGE_2_RUNNING_PROCESSES = 2   # Process tree, PPID/PID, memory maps
    STAGE_3_NETWORK_CONNECTIONS = 3 # Active sockets, open listening ports
    STAGE_4_LOGGED_IN_USERS = 4     # Active sessions, logged-in accounts
    STAGE_5_SCHEDULED_TASKS = 5     # Cron jobs, AT jobs, Scheduled Tasks
    STAGE_6_REGISTRY_KEYS = 6       # Run keys, Services, sensitive hives
    STAGE_7_EVENT_LOGS = 7          # Windows Event Logs (EVTX), syslog
    STAGE_8_TEMP_FILES = 8          # Temp folders, browser caches, prefetch
    STAGE_9_SERVICES_INSTALLS = 9   # Installed software, system services
    STAGE_10_SYSTEM_METADATA = 10   # Hostname, OS build, timezone, uptime

VOLATILITY_PLAN = [
    {
        "stage": VolatilityStage.STAGE_1_LIVE_MEMORY,
        "name": "Live Memory Content",
        "description": "Volatile memory dump and process injection artifacts",
        "collector": "collect_memory_artifacts"
    },
    {
        "stage": VolatilityStage.STAGE_2_RUNNING_PROCESSES,
        "name": "Process Execution Tree",
        "description": "Process lists, command-line arguments, environment blocks",
        "collector": "collect_processes"
    },
    {
        "stage": VolatilityStage.STAGE_3_NETWORK_CONNECTIONS,
        "name": "Active Network Connections",
        "description": "TCP/UDP connections, established sessions, routing table",
        "collector": "collect_network_sockets"
    },
    {
        "stage": VolatilityStage.STAGE_4_LOGGED_IN_USERS,
        "name": "Logged-in Users and Sessions",
        "description": "Active interactive sessions, terminal sessions, logon tokens",
        "collector": "collect_sessions"
    },
    {
        "stage": VolatilityStage.STAGE_5_SCHEDULED_TASKS,
        "name": "Scheduled Tasks & Persistence",
        "description": "Persistence mechanisms, scheduled jobs, startup entries",
        "collector": "collect_scheduled_tasks"
    },
    {
        "stage": VolatilityStage.STAGE_6_REGISTRY_KEYS,
        "name": "Sensitive Registry Hives",
        "description": "Windows Registry Run/RunOnce, CurrentVersion, Security hives",
        "collector": "collect_registry"
    },
    {
        "stage": VolatilityStage.STAGE_7_EVENT_LOGS,
        "name": "System & Security Event Logs",
        "description": "System, Security, Application logs, PowerShell logs",
        "collector": "collect_event_logs"
    },
    {
        "stage": VolatilityStage.STAGE_8_TEMP_FILES,
        "name": "Temporary & Staged Files",
        "description": "%TEMP%, prefetch files, recently created binaries",
        "collector": "collect_temp_files"
    },
    {
        "stage": VolatilityStage.STAGE_9_SERVICES_INSTALLS,
        "name": "Installed Services & Software",
        "description": "System services configuration, installed packages list",
        "collector": "collect_services"
    },
    {
        "stage": VolatilityStage.STAGE_10_SYSTEM_METADATA,
        "name": "System Configuration & Metadata",
        "description": "OS details, hardware configuration, network adapters",
        "collector": "collect_system_info"
    }
]

def get_collection_plan() -> List[Dict[str, Any]]:
    """Return ordered 10-stage collection plan."""
    return sorted(VOLATILITY_PLAN, key=lambda x: x["stage"])
