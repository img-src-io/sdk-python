import importlib.metadata

__title__: str = "img-src"
__version__: str = "0.4.1"

try:
    if __package__ is not None:
        __version__ = importlib.metadata.version(__package__)
except importlib.metadata.PackageNotFoundError:
    pass

__user_agent__: str = f"img-src-python/{__version__}"
