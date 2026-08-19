from app.services.search_service import search_service


class WebSearchTool:

    name = "web_search"

    description = "Search the live web."

    def search_web(
        self,
        query: str,
        max_results: int = 10,
    ):
        return search_service.search(
            query,
            max_results,
        )

    def get_webpage_content(
        self,
        url: str,
    ):
        return search_service.get_url_content(
            url
        )


web_search_tool = WebSearchTool()
