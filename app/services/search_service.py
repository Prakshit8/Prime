import requests
from bs4 import BeautifulSoup


class SearchService:

    def search(
        self,
        query: str,
        max_results: int = 10,
    ):

        try:

            from ddgs import DDGS

            results = []

            with DDGS() as ddgs:

                for item in ddgs.text(
                    query,
                    max_results=max_results,
                ):

                    results.append({
                        "title":
                            item.get("title", ""),
                        "url":
                            item.get("href", ""),
                        "snippet":
                            item.get("body", ""),
                        "source": "duckduckgo",
                        "published_date": item.get("date"),
                    })

            return results

        except Exception as error:

            raise RuntimeError(
                f"Web search failed: {error}"
            ) from error

    def get_url_content(
        self,
        url: str,
    ):

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent":
                    "Mozilla/5.0 PRIME AI Assistant"
            },
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser",
        )

        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
        ]):
            element.decompose()

        text = soup.get_text(
            separator=" ",
            strip=True,
        )

        return {
            "url": url,
            "content": text[:15000],
            "length": min(len(text), 15000),
        }


search_service = SearchService()
