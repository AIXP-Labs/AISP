"""Keep each wheel build independent of files left in the checkout's build/ directory."""

from tempfile import TemporaryDirectory

from setuptools import setup


if __name__ == "__main__":
    with TemporaryDirectory(prefix="aisp-build-") as build_dir:
        setup(options={"build": {"build_base": build_dir}})
