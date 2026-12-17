import socket
import subprocess
from typing import Optional

from adapter.output.logging.logger import get_logger
from domain.url_fetcher.url_fetcher import URLFetcher, DownloadFileError, FetchDataError

logger = get_logger(__name__)


class CurlURLFetcher(URLFetcher):
    def fetch_data(self, url: str) -> Optional[str]:
        curl_process = subprocess.run(f'curl -L "{url}"', shell=True, capture_output=True)
        if curl_process.returncode > 0:
            raise FetchDataError(
                f'Error occurred fetching URL: stdout: {curl_process.stdout}, stderr:{curl_process.stderr}')
        return curl_process.stdout.decode("utf-8")

    def download_file(self, url: str, pathname: str) -> bool:
        # FIXME: eventlet raises an exception when:
        #   - Using https connection where ssl is involved.
        #   - Patching via eventlet.
        # More info here: https://bugs.launchpad.net/manila/+bug/1833160
        #
        # r = requests.get(url, allow_redirects=True)
        # open(pathname, 'wb').write(r.content)
        # or
        # with urllib.request.urlopen(url) as response, open(pathname, 'wb') as out_file:
        #     shutil.copyfileobj(response, out_file)
        #
        # The roundabout is using a shell command to download the file
        curl_process = subprocess.run(f'curl -L --output {pathname} "{url}"', shell=True, capture_output=True)
        if curl_process.returncode > 0:
            raise DownloadFileError(
                f'An error occurred fetching URL: stdout: {curl_process.stdout}, stderr:{curl_process.stderr}')
        return True

    def internet_on(self, host="8.8.8.8", port=53, timeout=3) -> bool:
        try:
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
            return True
        except socket.error as ex:
            logger.info(f"No internet detected: %s", ex)
            return False
