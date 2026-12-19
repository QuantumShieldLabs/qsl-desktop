# CLAUDE.md — qsl-desktop (thin pointer; governance is authoritative)

Goals: G4 (primary), supports G1–G5

This repository is a satellite of qsl-protocol. All directive, queue, and
decision authority lives in the qsl-protocol governance spine; work here
occurs only when a qsl-protocol NA directive explicitly authorizes it.

Read first: README.md and DECISIONS.md in this repo, then the qsl-protocol
spine (START_HERE.md, GOALS.md, AGENTS.md, CODEX_RULES.md, NEXT_ACTIONS.md,
docs/ops/DIRECTOR_OPERATIONS.md). Every rule addressed to "Codex" binds you.

Hard boundaries for this repo:
- qsl-desktop is the DESKTOP CLIENT (GUI) satellite. v1 is Linux-only
  (roadmap decision D-A / locked decision L9).
- The public Linux prototype links the `qsc` client in process. The
  [Desktop manifest](src-tauri/Cargo.toml) pins the Git revision and
  [Cargo.lock](Cargo.lock) records the resolved dependency. A pin change
  requires separate, explicit authorization.
- Fail-closed everywhere; no best-effort parsing.
- No dependency/lockfile/workflow mutation unless the active qsl-protocol
  NA lane explicitly authorizes it.
- Merge commits only; no squash/rebase/force-push/amend after PR creation.
- Publish class summaries only; raw private values remain proof-root-only.
- Follow the [current capabilities](README.md#current-capabilities). The
  public prototype cannot send or receive messages. The [v7 study](docs/interface-study/v7/README.md)
  simulates conversations and network state. Do not infer release readiness,
  independent security review or live connectivity from a preview.

Precedence: this file is a pointer only; the governance spine wins on any
conflict.
