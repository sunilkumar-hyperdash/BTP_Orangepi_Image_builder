from pathlib import Path


def absolute_path_of(path):
    return str(Path(path).absolute().resolve())


def name_of(path):
    return str(Path(path).name)
