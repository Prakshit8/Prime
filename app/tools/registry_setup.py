from app.tools.registry import tool_registry

from app.tools.gmail_tool import gmail_tool
from app.tools.memory_tool import memory_tool
from app.tools.reminders_tool import reminders_tool
from app.tools.system_tool import system_tool
from app.tools.tasks_tool import tasks_tool
from app.tools.web_search_tool import web_search_tool
from app.tools.whatsapp_tool import whatsapp_tool


def register_tools():
    if tool_registry.list_tools():
        return tool_registry

    # Gmail
    tool_registry.register(
        "gmail_search",
        "Search Gmail messages.",
        gmail_tool.search_emails,
    )

    tool_registry.register(
        "gmail_important",
        "Get recent inbox messages for Prime to analyze.",
        gmail_tool.get_important_emails,
    )

    tool_registry.register(
        "email_draft",
        "Create a Gmail draft.",
        gmail_tool.draft_email,
    )

    tool_registry.register(
        "email_send",
        "Send a Gmail message.",
        gmail_tool.send_email,
    )

    # Web
    tool_registry.register(
        "web_search",
        "Search the live web.",
        web_search_tool.search_web,
    )

    tool_registry.register(
        "get_webpage_content",
        "Read webpage content.",
        web_search_tool.get_webpage_content,
    )

    # WhatsApp
    tool_registry.register(
        "whatsapp_send",
        "Send WhatsApp message.",
        whatsapp_tool.send_message,
    )

    # Tasks
    tool_registry.register(
        "task_create",
        "Create a task.",
        tasks_tool.create_task,
    )

    tool_registry.register(
        "task_list",
        "List tasks.",
        tasks_tool.list_tasks,
    )

    tool_registry.register(
        "task_complete",
        "Complete a task.",
        tasks_tool.complete_task,
    )

    tool_registry.register(
        "task_update",
        "Update a task.",
        tasks_tool.update_task,
    )

    tool_registry.register(
        "task_delete",
        "Delete a task.",
        tasks_tool.delete_task,
    )

    # Reminders
    tool_registry.register(
        "reminder_create",
        "Create a reminder.",
        reminders_tool.create_reminder,
    )

    tool_registry.register(
        "reminder_list",
        "List upcoming reminders.",
        reminders_tool.list_reminders,
    )

    # Memory
    tool_registry.register(
        "memory_save",
        "Save persistent memory.",
        memory_tool.save_memory,
    )

    tool_registry.register(
        "memory_search",
        "Search persistent memory.",
        memory_tool.search_memory,
    )

    tool_registry.register(
        "memory_get",
        "Get persistent memory.",
        memory_tool.get_memory,
    )

    tool_registry.register(
        "memory_update",
        "Update persistent memory.",
        memory_tool.update_memory,
    )

    tool_registry.register(
        "memory_delete",
        "Delete persistent memory.",
        memory_tool.delete_memory,
    )

    tool_registry.register(
        "system_status",
        "Get PRIME service status.",
        system_tool.get_status,
    )

    return tool_registry
