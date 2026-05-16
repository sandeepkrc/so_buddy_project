import sys
import re
import requests
import webbrowser

class StackOverflowBuddy:
    """
    A library that hooks into Python's error handling to automatically
    fetch Stack Overflow solutions when a script crashes.
    """
    def __init__(self):
        self.api_url = "https://api.stackexchange.com/2.3/search/advanced"

    def clean_error_message(self, error_msg: str) -> str:
        """Strips out specific file paths or quotes to leave a clean error string."""
        # Remove literal file paths (e.g., File "C:/Users/name/app.py")
        clean = re.sub(r'File ".*?", line \d+, in .*', '', error_msg)
        # Keep only the main Exception name and description
        return clean.strip().split('\n')[-1]

    def search_stack_overflow(self, query: str) -> list:
        """Queries the Stack Exchange API for relevant threads."""
        params = {
            "order": "desc",
            "sort": "relevance",
            "q": query,
            "tagged": "python",
            "site": "stackoverflow",
            "pagesize": 3  # Just give the top 3 results
        }
        try:
            response = requests.get(self.api_url, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("items", [])
        except requests.exceptions.RequestException:
            print("\033[91mCould not connect to Stack Overflow. Please check your internet connection.\033[0m")
            return []

    def exception_handler(self, exc_type, exc_value, exc_traceback):
        """Custom handler to replace Python's default crash behavior."""
        # First, print the normal traceback so the developer sees the original error
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        
        error_string = f"{exc_type.__name__}: {exc_value}"
        clean_query = self.clean_error_message(error_string)
        
        print("\n" + "="*50)
        print(f"\033[94m🔮 StackOverflowBuddy: Searching for a fix for:\033[0m\n   '\033[91m{clean_query}\033[0m'...")
        print("="*50)
        
        results = self.search_stack_overflow(clean_query)
        
        if not results:
            print("\033[91mNo exact matches found on Stack Overflow. Try simplifying your error.\033[0m")
            return

        for idx, item in enumerate(results, 1):
            print(f"\n\033[92m[{idx}] {item['title']}\033[0m")
            print(f"    🔗 \033[94mLink: {item['link']}\033[0m")
            print(f"    📊 Score: {item['score']} | Answer Count: {item['answer_count']}")

        # Prompt user to open a link
        print("\n\033[93mType the number of the link to open it in your browser, or press Enter to skip:\033[0m")
        choice = input("> ").strip()
        if choice.isdigit():
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(results):
                webbrowser.open(results[choice_idx]['link'])

    def enable(self):
        """Overwrites Python's global exception handler."""
        sys.excepthook = self.exception_handler