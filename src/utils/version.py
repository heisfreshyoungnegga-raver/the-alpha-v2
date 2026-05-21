from importlib.metadata import version as _pkg_version

VERSION = "2.0.0"


def get_version() -> str:
    try:
        return _pkg_version("the-alpha")
    except Exception:
        return VERSION
