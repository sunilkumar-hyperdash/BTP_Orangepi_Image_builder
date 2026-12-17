from domain.url_fetcher.url_fetcher import URLFetcher


class FakeURLFetcher(URLFetcher):
    def __init__(self):
        self.expected_result = True
        self.expected_fetch_data_result = None

    def download_file(self, url: str, pathname: str) -> bool:
        return self.expected_result

    def fetch_data(self, url: str) -> str:
        return self.expected_fetch_data_result

    def download_file_should_fail(self, yes_or_no: bool):
        self.expected_result = yes_or_no

    def fetch_data_should_return(self, data: str):
        self.expected_fetch_data_result = data
