from app.services.reminder_service import reminder_service


class RemindersTool:
    def create_reminder(
        self,
        title: str,
        date: str,
        time: str | None = None,
        category: str = "general",
        source: str = "manual",
        description: str = "",
        email_id: str | None = None,
    ):
        return reminder_service.create_reminder(
            title=title,
            date=date,
            time=time,
            category=category,
            source=source,
            description=description,
            email_id=email_id,
        )

    def list_reminders(self):
        return reminder_service.get_reminders()


reminders_tool = RemindersTool()
