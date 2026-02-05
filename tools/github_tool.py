from agno.tools import Toolkit
import requests
import os
from utils.cache import cached
import time

class GitHubTool(Toolkit):
    def __init__(self):
        super().__init__(name="github_search")
        self.register(self.run)

    @cached(ttl_seconds=3600)
    def run(self, query: str):
        headers = {
            "Authorization": f"token {os.getenv('GITHUB_TOKEN')}"
        }
        url = f"https://api.github.com/search/repositories?q={query}"
        
        # Retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                res = requests.get(url, headers=headers, timeout=10)
                res.raise_for_status()
                data = res.json()
                return [
                    {
                        "name": repo["name"],
                        "stars": repo["stargazers_count"],
                        "url": repo["html_url"]
                    }
                    for repo in data.get("items", [])[:5]
                ]
            except Exception as e:
                print(f"[GitHubTool] Attempt {attempt+1} failed: {e}")
                if attempt == max_retries - 1:
                    # Final attempt failed
                    raise e
                time.sleep(1) # Backoff
        
        return []
