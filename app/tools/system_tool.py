from app.services.system_service import system_service


class SystemTool:
    def get_status(self):
        return system_service.get_status()


system_tool = SystemTool()
