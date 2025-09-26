from pathlib import Path

import setuptools

lib_folder = Path(__file__).absolute().parent
req_file_path = lib_folder / "requirements.txt"
assert req_file_path.is_file()

install_requires = []
with open(req_file_path) as f:
    install_requires = f.read().splitlines()

setuptools.setup(
    name="mlflow-logger",
    version="1.0.0",
    url="I Putu Agi Karasugi",
    author="agikarasugi@verihubs.com",
    author_email="https://gitlab.com/verihubs-vision/mlflow-logger",
    packages=setuptools.find_packages(),
    keywords=["mlflow", "logging"],
    include_package_data=True,
    install_requires=install_requires,
)
