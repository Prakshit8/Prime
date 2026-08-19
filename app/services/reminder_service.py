from datetime import datetime
from pathlib import Path

from app.services.json_store import JsonListStore

BASE_DIR = Path(__file__).resolve().parents[2]
FILE = BASE_DIR / "data" / "reminders.json"


class ReminderService:

    def __init__(self):
        self.store = JsonListStore(FILE)

    def _load(self):
        return self.store.read()

    def _save(self, data):
        self.store.write(data)

    def create_reminder(
        self,
        title,
        date,
        time=None,
        category="general",
        source="manual",
        description="",
        email_id=None,
    ):

        reminders = self._load()
        for reminder in reminders:
            if email_id and reminder.get("email_id") == email_id:
                return reminder
            if (
                reminder.get("title") == title
                and reminder.get("date") == date
                and reminder.get("time") == time
            ):
                return reminder

        reminder = {
            "id": self.store.next_id(reminders),
            "title": title,
            "date": date,
            "time": time,
            "category": category,
            "source": source,
            "description": description,
            "email_id": email_id,
            "completed": False,
            "created_at":
                datetime.now().isoformat(),
        }

        reminders.append(reminder)

        self._save(reminders)

        return reminder

    def get_reminders(self):
        return self._load()

    def get_upcoming_reminders(self):

        today = datetime.now().date()

        result = []

        for reminder in self._load():

            try:

                date = datetime.strptime(
                    reminder["date"],
                    "%Y-%m-%d",
                ).date()

                if date >= today:
                    result.append(reminder)

            except Exception:
                continue

        return result


reminder_service = ReminderService()
