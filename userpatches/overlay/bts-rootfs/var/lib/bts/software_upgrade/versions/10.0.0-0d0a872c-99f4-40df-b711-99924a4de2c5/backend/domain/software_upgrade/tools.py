import hashlib
import os
import subprocess
import zipfile

from domain.url_fetcher.url_fetcher import DownloadFileError


def download_file(url: str, pathname: str):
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
    response = subprocess.run(f'curl -L --output {pathname} "{url}"',
                              shell=True,
                              stdout=open(os.devnull, 'wb'),
                              stderr=open(os.devnull, 'wb'))
    if response.returncode > 0:
        raise DownloadFileError


def check_hash(value: str, pathname: str) -> bool:
    with open(pathname, 'rb') as file:
        return value == hashlib.sha256(file.read()).hexdigest()


def extract(zip_filename: str, dest_dir: str):
    with zipfile.ZipFile(zip_filename, 'r') as zip_ref:
        zip_ref.extractall(dest_dir)


def make_symlinks(src_dir: str, dest_dir: str):
    if os.path.isdir(dest_dir):
        os.unlink(dest_dir)
    os.symlink(src_dir, dest_dir)
