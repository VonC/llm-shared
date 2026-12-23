"""Release workflow services, imported only after isolated readiness checks.

Git execution/environment, physical paths, strict domain configuration, managed
writes, artifact capabilities, operation ownership, shared strict record
decoding (`lock_records`), invocation, input transport, dispatch and result
rendering are explicit submodules. The `git_cliff` package (v0.14.0 item 3)
holds pinned git-cliff provisioning; Step 1 of v0.14.0 git-cliff-provisioning
ships its tested-pin manifest, which the schemas import, and its download
budget policy. Step 2 adds the Windows child layer: `windows_native`
(declarations), `windows_child` (children contained in a kill-on-close job
from their creation) and `windows_guard` (the use guard). The initializer
stays dependency-free for readiness;
configuration and schema imports happen only after runtime validation.
The `changelog` package (v0.14.0 item 4) holds generated and curated
changelogs; Step 1 of v0.14.0 changelog-management ships its settings. Step 2
adds `managed_evidence` and `managed_transition`, the shared managed-file
transition (create, replace, delete, evidence of both prefixes) that the
version and changelog domains write through; `version_evidence` and
`version_transition` stay the version layer over it.
Step 3 of v0.14.0 build-release-lifecycle adds the Git adapters of the release
lifecycle beside `git`: `git_calls` (call-scoped variants of the pinned
context), `git_objects`, `git_refs`, `git_index` and `git_queries`.
Step 4 adds the `lifecycle` package, first with the tooling's identity and its
minimum version.
"""


# eof
