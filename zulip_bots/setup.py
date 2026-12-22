from setuptools import find_packages, setup

IS_PYPA_PACKAGE = False


package_data = {
    "": ["doc.md", "*.conf", "assets/*"],
    "zulip_bots": ["py.typed"],
}

# IS_PYPA_PACKAGE should be set to True before making a PyPA release.
if not IS_PYPA_PACKAGE:
    package_data[""].append("fixtures/*.json")
    package_data[""].append("logo.*")

setup(
    packages=find_packages(),
    package_data=package_data,
)
