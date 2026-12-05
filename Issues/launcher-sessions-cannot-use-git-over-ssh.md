# Issue: `git fetch` and `git push` over ssh fail inside `raw-convmem-claude` sessions

**Status:** Open. A workaround works; the launchers are not fixed.
**Severity:** Low to Medium. Every agent session started with a raw launcher hits it on its first `git fetch`, and the ConvMem protocol requires a push after every commit. The workaround skips `~/.ssh/config`, which would break a host alias or a non-default key.
**Discovered:** 2026-11-24, the chroma embed-identity session; cause worked out the same day by Claude (Sonnet 5.5)
**Arc:** none (ad-hoc); `~/raw` launchers
**Files:** `~/raw/bin/raw-mask` (the `bwrap` call), `~/raw/bin/raw-claude` (lines 44 to 68, which unset `RAW_NOMASK` so masking stays on in follow mode), `~/raw/bin/raw-convmem-claude`

## Evidence

- Error seen in the session: `Bad owner or permissions on /etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf`.
- The session's Claude process runs as `bwrap --dev-bind / / --ro-bind .../CLAUDE.md ... --ro-bind .../skills -- claude ...`. Its `/proc/<pid>/uid_map` is `1000 1000 1`: only your uid is mapped.
- In a user namespace like that, root-owned files show up owned by `nobody` (`unshare -U ls -ln /etc/ssh/ssh_config.d/` shows 65534). ssh refuses system config files that are not owned by root.
- On the host the files are `root:root`, and plain `git ls-remote` works from a shell that is not under `bwrap`. So there is nothing to fix on the host. Do not `chown` anything under `/etc`.
- Checked only for `raw-convmem-claude --follow`. The Codex and Kiro launchers were not checked.

## Workaround

`GIT_SSH_COMMAND='ssh -F /dev/null'` for every git command that talks to the remote (it also skips `~/.ssh/config`). In zsh, write the refspec as `"${branch}:refs/heads/${branch}"`: `"$branch:refs/heads/..."` is parsed as a `:r` modifier.

## Suggested direction

Export `GIT_SSH_COMMAND='ssh -F ~/.ssh/config'` in the launcher, which skips the system config but keeps the user one. Untested. Check it with `git ls-remote origin` from inside a launched session, for each launcher. Alternatively map root into the namespace so system files keep their owner; that changes what the sandbox shows the client and needs a decision.

**Resolved when:** a launched session can `git fetch` and `git push` over ssh with no per-session workaround, or the workaround is written into the ConvMem agent instructions as the supported way.
