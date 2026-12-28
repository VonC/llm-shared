"""What a command does when the tooling is below the minimum version its project declares.

Step 4 of v0.14.0 build-release-lifecycle (design decision Q14). The module
imports the standard library only, because the dispatcher's table needs it
before any preflight dependency is loaded.
"""

from __future__ import annotations

from enum import Enum


class MinimumClass(Enum):
    """The three behaviors below the minimum, or with a tooling of unknown version."""

    STOPS = "stops before any change"
    WARNS = "warns, and trusts no declaration of the project"
    RECORD_ONLY = "reads no declaration at all, and compares nothing"


# eof
