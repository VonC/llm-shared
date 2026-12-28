#!/bin/sh
# Run the configured OpenPGP program for Git without any passphrase prompt:
# a passphrase that is not cached fails at once instead of opening a window.
exec "${LLM_SHARED_RELEASE_GPG:-gpg}" --batch --pinentry-mode error "$@"
