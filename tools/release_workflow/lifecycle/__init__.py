"""The release lifecycle: a release, its recovery and the next snapshot around a project's own build.

Step 4 of v0.14.0 build-release-lifecycle ships what every command needs to know
about the tooling that runs it: `minimum_class` (what a command does below the
minimum a project declares), `tooling_minimum` (the tooling's version, its
comparison and the single tag fetch) and `tooling` (its fingerprint and the
policy for a modified one). Step 5 adds what stands between `pre` and a
consuming build: `words` (the legacy words and the build arguments), `handoff`
(the batch file that carries the values) and `owner` (the command processor
that runs the build). Step 6 adds the transaction itself: `record` (its durable
record), `transaction` (its changes, intents and lock), `pending` (what an
artifact home still holds of one) and `admission` (whether a standalone writer
may start). The initializer imports nothing.
"""


# eof
