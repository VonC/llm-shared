"""The release lifecycle: a release, its recovery and the next snapshot around a project's own build.

Step 4 of v0.14.0 build-release-lifecycle ships what every command needs to know
about the tooling that runs it: `minimum_class` (what a command does below the
minimum a project declares), `tooling_minimum` (the tooling's version, its
comparison and the single tag fetch) and `tooling` (its fingerprint and the
policy for a modified one). The initializer imports nothing.
"""


# eof
