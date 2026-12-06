---
name: winbox
description: "Smoke-test Windows, WSL, and GUI software on winbox, Jacob's Citrix VDI mock PC. Use when testing work-bound repos, proxy/TLS/ASR behavior, or Windows builds before porting — even if the user only says test on Windows. Not for Linux-only checks."
---

# Winbox (Citrix VDI mock)

Run pre-port Windows, WSL, and GUI smoke tests on `winbox` (`192.168.8.234` / `winbox.lan`) through the `winbox` CLI (`~/.local/bin/winbox`, source at `~/dev/winbox-corp-env`). Run `winbox --help` and `winbox <subcmd> --help` for flags.

## Guardrails

- **Start with preflight.** Run `winbox status` before any test. If it exits `2` (`DRIFT`) — for example, Windows Update re-enabled the Intel GPU — fix the drift (`winbox profile citrix` + `winbox reboot --wait`) before trusting timings or security checks.
- **Test as non-admin by default.** `winbox exec` defaults to standard user `corpuser` (`ssh winbox-user`), matching a real Citrix VDI. Use `--admin` (`jacob`) only for harness administration, never to validate user installers, symlinks, or file permissions.
- **Stage only in `C:\Runs\<name>`.** Copy code with `winbox sync <dir> <name>` and delete it with `winbox clean <name>` when done. Leave `C:\Users\jacob` untouched.
- **Reboot after any GPU change.** Toggling the hardware GPU (`profile citrix|strict` ↔ `fast`) breaks WSL VM creation (`0x800705b4`) until `winbox reboot --wait`.
- **Keep harness secrets off disk and out of output.** Never read, copy, or print `C:\ProgramData\CorpEnv\state\corpuser-pw.txt` or `C:\ProgramData\CorpEnv\mitmproxy\`.

## Corporate environment gotchas

- **Proxy & TLS inspection (`proxy.corp.test:3128`):** HTTP/1.1 only, CONNECT allowed only to port 443, direct internet blocked for Windows and WSL. Out of the box, `uv`, `npm`, and OpenSSL `git` fail TLS verification on purpose. Pass `--with-corp-certs` (sets `UV_SYSTEM_CERTS=1`, `NODE_EXTRA_CA_CERTS`, `PIP_CERT`) and `git -c http.sslBackend=schannel` when exercising the fixed corporate path; omit them when verifying default failure messages.
- **Profiles:** `citrix` (default: GPU off, CPU 60% / no turbo, 35 ms proxy RTT, 16 ASR block + 2 audit), `strict` (GPU off, CPU 45%, 60 ms RTT, mirror-only airgap blocking PyPI/npm/crates/GitHub, PAC mode, 18 ASR block), `fast` (GPU on, 100% CPU, 0 ms RTT). Pass `--no-gpu-change` to tweak latency/airgap/CPU without rebooting.
- **GUI apps require Session 1.** SSH runs in Session 0 (no desktop, tray, or DPI scaling). Launch desktop apps (`agent-plugins`, `player-two`, non-headless Edge) with `winbox exec --gui` and capture the desktop with `winbox snap /tmp/winbox-snap.png`.
- **AI app adapters:** Run `winbox seed-ai-apps` before testing `agent-plugins` so mock Claude, Cursor, Copilot, VS Code, Grok, Codex, and OpenCode configs exist under `corpuser`.

## Standard smoke-test loop

1. **Preflight:** Run `winbox status`. Confirm `OK`, expected profile, and (for GUI tests) `gui_sessions >= 1`.
2. **Stage:** Run `winbox sync <local-repo> <run-name> --clean`.
3. **Execute:**
   - Windows CLI/build: `winbox exec --cwd 'C:\Runs\<run-name>' [--with-corp-certs] -- <cmd>`
   - WSL Ubuntu 24.04: `winbox exec --wsl --cwd '/mnt/c/Runs/<run-name>' [--with-corp-certs] -- <cmd>`
   - GUI app: `winbox exec --gui --cwd 'C:\Runs\<run-name>' -- <cmd>`, then `winbox snap /tmp/winbox-snap.png` and inspect the PNG.
4. **Diagnose failures immediately:** On any unexpected 403, TLS error, missing binary, or silent exit, run `winbox diag --since 15` to inspect proxy blocks/TLS errors, Defender/ASR events (`1116`/`1117`/`1121`/`1122`), and Windows crash logs (`1000`/`1002`).
5. **Clean up:** Run `winbox clean <run-name>` (or `winbox reset-user --deep` when a clean pooled-VDI state is required). Done when tests pass under `corpuser`, diagnostics show zero unexpected Defender/proxy blocks, and `C:\Runs\<run-name>` is removed.

## Example

```bash
# Smoke-test a Python CLI under standard Citrix constraints
winbox status
winbox sync ~/dev/agent-cli agent-cli-smoke --clean
winbox exec --cwd 'C:\Runs\agent-cli-smoke' --with-corp-certs -- uv run pytest -q
# If anything fails or gets quarantined:
winbox diag --since 10
# Clean up staging directory:
winbox clean agent-cli-smoke
```

## Harness changes

Edit scripts in `~/dev/winbox-corp-env` (source of truth), push with `winbox deploy-harness --apply --profile citrix`, reboot if GPU changed (`winbox reboot --wait`), and confirm `winbox verify` exits `0`.
