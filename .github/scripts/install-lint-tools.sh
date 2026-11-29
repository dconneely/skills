#!/bin/sh
#
# Installs CI's Lint tools into <bindir>: Linux x86-64 release binaries at
# pinned versions, checked against pinned SHA-256s. Versions are meant to
# match the locally installed tools the hooks run, but nothing checks it (see
# the Lint job in ci.yml). Copied from the dotfiles' script of the same name.
# ShellCheck is here only for actionlint, which runs it on each workflow
# `run:` step; the shellcheck hook brings its own.
#
# usage: install-lint-tools.sh <bindir>

set -eu

bindir="${1:?usage: install-lint-tools.sh <bindir>}"
mkdir -p "$bindir"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# fetch <url> <sha256> <the binary's path inside the archive>
# By relative name in $work, since a Windows-form path breaks sha256sum
# (a `\` prefix) and GNU tar ("host:file")
fetch() {
    name="${1##*/}"
    curl -fsSL -o "$work/$name" "$1"
    (cd "$work" && echo "$2  $name" | sha256sum -c - && tar -xf "$name" "$3")
    mv "$work/$3" "$bindir/"
}

# SHA-256 from Gitleaks' own checksums file for this release
fetch https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz \
    551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb \
    gitleaks

# SHA-256 from actionlint's own checksums file for this release
fetch https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz \
    8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8 \
    actionlint

# No checksums file is published for this one, so this is GitHub's
# recorded digest. (A comment can't start with its name, which ShellCheck
# reads as a directive.)
fetch https://github.com/koalaman/shellcheck/releases/download/v0.11.0/shellcheck-v0.11.0.linux.x86_64.tar.xz \
    8c3be12b05d5c177a04c29e3c78ce89ac86f1595681cab149b65b97c4e227198 \
    shellcheck-v0.11.0/shellcheck
