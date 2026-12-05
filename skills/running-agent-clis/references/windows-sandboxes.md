---
ownership: authored
---

# Windows sandboxes

How common tools fail inside an agent harness's Windows sandbox (an AppContainer or restricted
token), whichever harness runs it. Each fact names the harness it was seen under.

## Shells

- Git for Windows' `sh` and `bash` (MSYS2) stop before running anything:
  `NtCreateDirectoryObject(\BaseNamedObjects\msys-2.0S5-...): 0xC0000022`, because the sandbox
  cannot create the shared kernel object MSYS2 needs. No setting fixes it inside the sandbox; run
  such scripts outside it through a narrow allow rule. `git <command> --help` fails the same way,
  since it starts `sh`. (Git for Windows 2.56.0 under agy 1.5.15, Windows, 2026-11-23; observed)
- `bash` on `PATH` can resolve to WSL's `bash.exe` in the Windows system folder rather than Git
  Bash; check with `Get-Command bash -All`. (Windows, 2026-11-23; observed)

## Git

- An `[include]` whose file the sandbox cannot read stops every Git command with
  `fatal: unable to access '<file>': Permission denied`; a missing include file is ignored, an
  unreadable one is not. Grant read access to the included file's folder, or set
  `GIT_CONFIG_GLOBAL=NUL` for read-only commands. (Git for Windows 2.56.0 under agy 1.5.15, Windows,
  2026-11-23; observed)
- Writes to `.git/` are denied, so staging and committing fail with
  `Unable to create '.../index.lock': Permission denied` and must run outside the sandbox. (Git for
  Windows 2.56.0 under agy 1.5.15, Windows, 2026-11-23; observed)

## Tools installed with Scoop

- Scoop's `apps` and `shims` folders were readable inside the sandbox, but a tool whose data Scoop
  keeps under `~/scoop/persist/` was not: with rustup installed by Scoop, `cargo` was "not
  recognized". Read-write access to `~/scoop/persist/rustup` fixed it; read-only is not enough,
  because cargo writes locks and its registry cache there. Downloading crates still needs network
  access, which the sandbox does not give. (rustup through Scoop under agy 1.5.15, Windows,
  2026-11-23; observed)

## Inter-process communication

- Herdr's CLI cannot reach its server's named pipe from inside the sandbox:
  `Access is denied. (os error 5)`, with advice about an elevated server that does not apply. Run
  `herdr` commands outside the sandbox. (Herdr 0.9.5 under agy 1.5.15, Windows, 2026-11-23;
  observed)

## Paths outside the workspace

- A command given a file outside the workspace failed with `Access is denied.` even when the agent's
  own file tools could edit that file, since the tools and the sandboxed terminal are governed
  separately. (agy 1.5.15, Windows, 2026-11-23; observed)
