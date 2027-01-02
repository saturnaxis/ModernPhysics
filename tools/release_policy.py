"""Which versions may replace the published book: chapter milestones and corrections."""
import re

# 1.5.00 is a chapter milestone; 1.5.01 to 1.5.99 correct it. Longer versions stay internal.
RELEASE = re.compile(r"1\.(?:[3-9]|1[0-2])\.[0-9]{2}")


def publishable(version):
    return isinstance(version, str) and RELEASE.fullmatch(version) is not None
