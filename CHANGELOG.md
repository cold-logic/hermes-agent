# Fork Changelog Ledger

Tracking upstream merges into `cold-logic/hermes-agent`, a fork of
`NousResearch/hermes-agent` with custom Jujutsu workspace integration,
HERMES_HOME_MODE, lifecycle guard, and GHCR publishing.

## Format

Each entry records the date, merge commit, upstream sync point, conflicts
encountered, fork-specific changes verified, and deployment impact.

---
## 2026-12-30 — sync to upstream `5b2b5712` (`v1.1.2`); fold `94986fe5`, fix primary-adapter multiplex secret scope

- **Merge commit**: `aebeea2dc25f82383ce0147660eff1efeb623419` — "Merge upstream/main into fork (2026-12-29 sync)"
- **Follow-up fixes**:
  - `b2b59dbf9ad9db04dda967e967318a9ccf420aab` — "fix(gateway): bind primary profile runtime scope for primary adapter creation in multiplex mode"
  - `8a65f20b43190ed4d6b496012785e0817c381fb5` — "fix(gateway): bind primary profile runtime scope during primary adapter connect in multiplex mode"
- **Local commit folded in**: `94986fe5d17e23b35cf9c01f0514767ae481c835` — "cron: stratified retention — silent successes age out on a clock, not the flat cap" (`NOISE_RETENTION_HOURS = 12`)
- **Upstream HEAD**: `5b2b57121b7137be4652669353c03e3dfacb1f6a` — "test(compaction): prune redundant test_should_compress_bool_shim_unchanged"
- **Upstream release**: **`v1.1.2`** (`e143806669d1f8ae13c5d965afc4959afe017f7a`, `pyproject.toml` version `1.0.6`, distance `3773` to `8a65f20b`).
- **Commits merged**: 9,593 since `94986fe5`; behind `9,593 → 0`, 47 ahead after merge + two scope fixes.
- **Image ID**: `sha256:8446730d2e58c8f1e618218bdf49a45f6c7b96fb410d726635dbeb2da9c54cbb` (**local-only, GHCR push skipped by user**; tagged locally as `hermes-agent-fork-test:latest` and `ghcr.io/cold-logic/hermes-agent:latest`).
- **Running version**: `Hermes Agent v1.0.6+3773 (2026.12.30) · upstream 8a65f20b`
- **Pushed**: `jj git push --bookmark main`; `origin/main` updated through `8a65f20b4319` + this changelog commit.

### Conflicts

**Zero textual conflicts** (`jj resolve --list` empty). Expected `main` bookmark
conflict (`8fed13f4` vs `5b2b5712`) resolved to `94986fe5` prior to merge, then advanced
to `aebeea2dc25f`. Merge tree vs `upstream/main` contained exactly the 14 expected
fork-payload/test files (2,243 insertions, 16 deletions).

### Post-merge fix (multiplex primary-adapter secret scope)

When a second profile (`/opt/data/profiles/blood-spine-mcp`) enabled multiplex mode on
boot, the volume-side `fluxer-platform` plugin hit `UnscopedSecretError` during
`validate_config()` (`FLUXER_BOT_TOKEN`) and `connect()` (`FLUXER_VOICE_SUPERVISOR_DISABLED`).
`_hot_start_primary_platforms()` already entered `_async_profile_runtime_scope(primary_home)`,
while boot and reconnect missed it:

1. `b2b59dbf` wraps `_prepare_primary_adapter()` (`gateway/run_platform_reconcile.py`)
   and `_reconnect_failed_platform()` creation (`gateway/run_adapters.py`) in
   `_async_profile_runtime_scope(primary_home)` when `_multiplex_on()` is True.
2. `8a65f20b` extends the same scope to `_connect_one_startup()` (`gateway/run_startup.py`)
   and `_reconnect_failed_platform()` connect (`gateway/run_adapters.py`).
3. Added `tests/gateway/test_primary_adapter_multiplex_scope.py` (3 passed, `ruff check`
   clean).

### Validation & invariants

- All fork invariants verified: `VALID_WORKSPACE_KINDS` includes `"jj"`,
  `HERMES_HOME_MODE=0710`, `_DATA_EXTENSIONS` + contextual `data_text`,
  `.github/workflows/docker-publish-fork.yml`, upstream `status_cleared_ids`,
  `NOISE_RETENTION_HOURS = 12`, `/usr/local/bin/jj` first in all `_JJ_CANDIDATES`/`_JJ2`,
  whole-branch squash, jj verbs.
- Fork pytest suites (`test_kanban_jj_workspace.py`,
  `test_lifecycle_guard_interpreter_mentions.py`, `test_execution_ledger.py`):
  **46 passed, 0 failed**.
- Broader `tests/hermes_cli/test_kanban*.py` + `tests/cron/test_lifecycle_guard*.py`:
  **945 passed, 4 skipped, 9 failed** (all 9 are untouched upstream
  `kanban_db_dispatch.py:2487` systemd-scope check under the host test runner).
- Multiplex scope suite (`test_primary_adapter_multiplex_scope.py`): **3 passed**.
- Existing gateway multiplex tests (`test_adapter_startup_secret_scope.py`,
  `test_multiplex_adapter_registry.py`, `test_multiplex_hot_serve.py`): **61 passed**.

### Deployment impact

- Rebuilt `hermes-hermes:latest` (`sha256:8615acf6fddf`, 7.57 GB) and recreated `hermes`
  only (`nowledge-mem`, `ollama`, `hermes-browser` untouched and healthy).
- Verified live: `fluxer`, `telegram`, `discord`, `api_server`, `webhook` all connected
  with `served_profiles: ['default', 'blood-spine-mcp']`; Webapp `:9119` serving with
  Basic Auth 302 on loopback/Traefik/Tailscale; s6 clean (`dashboard` down, 6 others up);
  Overmind 6/6 running; Gatekeeper `C1+C2+C4` active.

---
## 2026-12-17 — sync to upstream `54a7413f`; zero textual conflicts, semantic jj repair validated

- **Merge commit**: `6f14c47eefc90dc3aef35b30a89e12c199faab3a` — "Merge upstream/main into fork (2026-12-17 sync)"
- **Upstream HEAD**: `54a7413f1de6116312cabcdc7dadaa5a7261768f` — "fix(desktop): drag an agent's New chat into a split (HADESK-418) (#168665)"
- **Upstream release**: **`v1.0.6`** (plus `canary.<timestamp>-v1.0.6` tags); unlike the v0.23 line, `pyproject.toml` now carries real version `1.0.6`, so `v1.0.6` is the install-stamp base.
- **Commits merged**: 9,213 since the previously pushed fork `17941c47` (including a 172-commit same-day second hop); behind `9,213 → 0`, fork payload 42 commits ahead after the merge.
- **GHCR digest**: `sha256:928e3dcbc169e2d3ae5ca078b9ec8a930f3b3675fdc8612cd0f8765460c971d0`
  (locally built `hermes-agent-fork-test` / local GHCR tag `3746d6732f61`, pushed)
- **Running version**: `v1.0.6+354.g6f14c47 (2026.9.24) · upstream 6f14c47e`
- **Pushed**: `jj git push --bookmark main`; `git ls-remote origin refs/heads/main` confirmed `6f14c47eefc90dc3aef35b30a89e12c199faab3a`

### Conflicts

**Zero textual conflicts** (`jj resolve --list` empty). The pre-existing conflicted
jj `main` bookmark was deliberately resolved with `jj bookmark set main -r @` after
validation; that was a ref conflict left by the in-progress sync, not a content
conflict.

The merge was nevertheless **semantically** broken in its first form. The merge
commit carries these repairs, all validated before push:

1. Upstream's `resolve_workspace()` refactor now falls through correctly for
   scratch/dir workspaces instead of raising `unknown workspace_kind: scratch`.
2. Removed a jj-branch-local `import shutil` that shadowed the module and turned
   best-effort scratch cleanup into `UnboundLocalError`.
3. Corrected jj templates to double-quoted `\n` strings; single-quoted jj strings
   emitted literal backslash-`n`, broke bookmark/change-id parsing, and silently
   fell back to `root()` workspaces.
4. Workspace creation reconciles behind or divergent `integration` with trunk
   before selecting the agent base.
5. Cleanup and manual `jj-integrate` now enumerate the whole `<base>..<agent-tip>`
   branch, squash intermediate commits into the tip oldest-first with
   `--use-destination-message`, and stop hard if any squash fails instead of
   rebasing only the tip and orphaning earlier work.
6. Empty final working-copy commits no longer drop earlier non-empty branch work;
   empty branches are skipped.
7. Conflict rebases park on `conflicts/<task_id>` and leave `integration` unchanged;
   manual integration is idempotent for changes already under `::integration`.
8. jj maintenance verbs were updated for current upstream APIs/path shapes
   (`connect_closing`, `promote_task(..., actor=...)`, post-dispatch
   `<repo>-jj-<task>` workspaces).
9. Lifecycle-guard data-file handling is contextual: data files merely read as
   data are not interpreted as shell, while executing them, stalled/crashed
   readers, oversized executed files, and live SQLite files still fail closed.

### Fork-specific changes verified surviving

`jj diff --from main@upstream --to main --name-only` is exactly the 12-file fork
payload/test surface (`+2,084/-16`):

```
.github/workflows/docker-publish-fork.yml
CHANGELOG.md
cron/lifecycle_guard.py
hermes_cli/kanban.py
hermes_cli/kanban_db.py
hermes_cli/kanban_db_workspace.py
hermes_cli/kanban_parser.py
hermes_cli/kanban_swarm.py
hermes_cli/service_manager.py
hermes_constants.py
tests/cron/test_lifecycle_guard_interpreter_mentions.py
tests/hermes_cli/test_kanban_jj_workspace.py
```

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard `_DATA_EXTENSIONS` semantics preserved with fail-closed execution paths ✓
- GHCR publishing workflow ✓
- `/usr/local/bin/jj` remains first in the jj binary candidates ✓
- CLI verbs `jj-status` / `jj-integrate` / `jj-test` registered and smoke-tested ✓
- install-stamp generated for the pushed merge: commit `6f14c47eefc90dc3aef35b30a89e12c199faab3a`, branch `main`, baseVersion `1.0.6`, displayVersion `1.0.6+354.g6f14c47`, distance `354`, source `local`, distribution `docker`, dirty `false` ✓

### Validation evidence

- Canonical affected-area suite: **387 passed, 0 failed, 4 skipped** across 19
  kanban/lifecycle/service/constants files; skips were macOS/Windows-only.
- jj workspace regression file: **10 passed**.
- Targeted `ruff check` / `ty check` and Python compilation passed.
- Real jj 0.48 smokes passed for behind-only fast-forward, divergent integration
  rebase, normal cleanup, multi-commit squash preservation, empty final
  working-copy commit preservation, conflict parking, manual multi-commit
  `jj-integrate`, `jj-status`, and enhanced `kanban show`.
- Remaining validation gap: committed tests still use subprocess fakes for most
  jj behavior; the full five-minute `jj-test` agent task was not run in this pass.

### Deployment impact (this pass)

- Pin bumps: node/ollama/chromedp index digests, nmem `0.10.128 → 0.10.141`,
  mise `2026.12.2 → 2026.12.11`, agy `1.5.23 → 1.6.0`, devin
  `3000.16.16 → 3000.17.20`, gh `2.106.0 → 2.108.0`, nub `0.11.3 → 0.11.4`,
  deno `2.9.8 → 2.9.9`, jj `0.47.1 → 0.48.0`, tmux `3.8 → 3.8a`,
  corepack `0.36.0 → 0.37.0`, Pingap `0.16.1 → 0.17.0`.
- Deployment image `hermes-hermes:latest` `39060aa9bbaf`; containers recreated:
  `hermes`, `nowledge-mem`, `ollama`, `browser`.
- Runtime verification passed: all four containers healthy/running; s6 + Overmind
  healthy; gateway serving webhook, fluxer, api_server, telegram, discord;
  `hermes kanban jj-status` exits cleanly.
- The previous cosmetic PM `install out of sync (pnpm)` warning no longer appears
  on CLI launches in this image.
- Root-owned plugin tree still blocks unused upstream default-plugin auto-installs
  (documented deployment drift); zulip/mattermost remain explicitly disabled.

---
---
## 2026-12-03 — sync to upstream `7b9f91ec`; clean 3-way merge across 18,089 commits

- **Merge commit**: `990c2152d84d5d1b94c351c28e6ea2f57ec18754` — "Merge upstream/main into fork (2026-12-03 sync)"
- **Upstream HEAD**: `okuxyvvm 7b9f91ec` — "plugin-catalog: add openshell (#163682)"
- **Upstream release**: **`v0.23.6`** (+ `rc.5-v0.23.6`, daily `canary.<timestamp>-v<ver>` tags — note the new canary naming, was `v<ver>+canary.<date>`); `pyproject.toml` version still `0.0.0` → `v2026.9.24` (`0.21.5`) remains the install-stamp base.
- **Commits merged**: 18,089 (behind 18,089 → 0; ahead 36 → 37 with the merge) — largest drift to date, ~26 days of upstream firehose
- **GHCR digest**: `sha256:bde207447a2582fe7044ae88f32412fd471f0b31f8dfe1827c019888fc7598c9`
  (locally built `hermes-agent-fork-test` `3fa34bd0`, tagged + pushed)
- **Running version**: `v0.21.5+39906 (2026.9.24) · upstream 990c2152`
- **Pushed**: `git push origin main` → `7f0d2755a8..990c2152d8`

### Conflicts

**Zero**: clean 3-way merge across 7,623 added files, 6,987 modified files, and
1,131 removed files. `jj resolve --list` empty. Merge-vs-upstream diff is strictly
the 9-file fork payload (`.github/workflows/docker-publish-fork.yml`,
`CHANGELOG.md`, `cron/lifecycle_guard.py`, `hermes_cli/kanban{,_db,_db_workspace,_parser,_swarm}.py`,
`hermes_cli/service_manager.py`; +1,604/−6).

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`, `kanban_db.py:117`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` (:517) ✓
- lifecycle_guard `_DATA_EXTENSIONS` (:311, 12 extensions) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids` in `agent/credential_pool_admin.py:35,:58`) ✓
- All `_JJ_CANDIDATES` lists keep `/usr/local/bin/jj` first
  (`kanban_db_workspace.py:472,:1092`; `kanban.py:523,:1439,:1596,:1737` + `_JJ2` :565) ✓
- CLI verbs `jj-status`/`jj-integrate`/`jj-test` registered (`kanban.py:1920`) ✓
- install-stamp regenerated on disk to `0.21.5+39906` (gitignored, not committed) ✓
- `fork-internals.md` symbol map unchanged — `resolve_workspace` (:1035),
  `_cleanup_workspace` (:429), `_jj_notify` (:354) all still in
  `kanban_db_workspace.py` ✓

### Deployment impact (this pass)

- Pin bumps: tailscale/node/ollama index digests, nmem 0.10.122 → 0.10.128,
  mise 2026.11.3 → 2026.12.2, agy 1.5.2 → 1.5.23, devin 3000.11.239 →
  3000.16.16, gh 2.103.3 → 2.106.0, nub 0.10.0 → 0.11.3, tmux 3.7c → 3.8,
  zellij 0.45.1 → 0.46.1. jj 0.48.0 deferred (mise registry lag).
- **Upstream schema migration**: `state.db` gained `resumable_subagents` — needed
  a post-deploy `hermes gateway restart` for the owning gateway to migrate it.
- **Upstream PM now prints `install out of sync (pnpm)`** on CLI launches — its
  managed-products check doesn't see the Docker lane's corepack-baked pnpm;
  cosmetic, tracked in the deployment backlog.
- Zulip + Mattermost adapters fail at connect — neither server container exists
  on the host right now (environmental, predates this pass).
- Containers recreated: `hermes`, `nowledge-mem`, `ollama`.

---
## 2026-11-07 — sync to upstream `cf7003f3`; clean 3-way merge across 2,185 commits

- **Merge commit**: `8f5d8c4a09c92ecbfe5834b4457a964993992216` — "Merge upstream/main into fork (2026-11-07 sync)"
- **Upstream HEAD**: `ltnsspku cf7003f3` — "fix(desktop): persist Bot Chat wake diagnostics"
- **Upstream release**: **`v0.23.0`** (+ `rc.2-v0.23.0`, daily `v0.23.0+canary.*` tags); `pyproject.toml` version still `0.0.0` → `v2026.9.24` (`0.21.5`) remains the install-stamp base.
- **Commits merged**: 2,185 (behind 2,185 → 0; ahead 34 → 35 with the merge)
- **GHCR digest**: `sha256:c2b3232cf6c5e8871ab0dfdf75826e1d9a6a74cbf8168ff73c902f1bf2a641e0`
  (locally built `hermes-agent-fork-test` `6e0a5d02`, tagged + pushed)
- **Running version**: `v0.21.5+21815 (2026.9.24) · upstream 8f5d8c4a`
- **Pushed**: `git push origin main` → `d77313e844..8f5d8c4a09`

### Conflicts

**Zero**: clean 3-way merge across 858 added files, 2,006 modified files, and 92
removed files. `jj resolve --list` empty. Merge-vs-upstream diff is strictly the
9-file fork payload (`.github/workflows/docker-publish-fork.yml`, `CHANGELOG.md`,
`cron/lifecycle_guard.py`, `hermes_cli/kanban{,_db,_db_workspace,_parser,_swarm}.py`,
`hermes_cli/service_manager.py`; +1,559/−6).

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`, `kanban_db.py:116`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` (:517) ✓
- lifecycle_guard `_DATA_EXTENSIONS` (:307, 12 extensions) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids` in `agent/credential_pool_admin.py`) ✓
- All `_JJ_CANDIDATES` lists keep `/usr/local/bin/jj` first
  (`kanban_db_workspace.py:479,:1099`; `kanban.py:523,:1418,:1575,:1716`) ✓
- install-stamp regenerated on disk to `0.21.5+21815` (gitignored, not committed) ✓
- `fork-internals.md` symbol map unchanged — `resolve_workspace`,
  `_cleanup_workspace`, `_jj_notify`, `_JJ_CANDIDATES` all still at their
  documented locations ✓

### Deployment impact (this pass)

- Pin bumps: node + ollama index digests, nmem 0.10.112 → 0.10.115,
  mise 2026.10.25 → 2026.11.3, agy 1.4.12 → 1.5.2, devin 3000.11.119 →
  3000.11.239, jj 0.46.0 → 0.47.1, nub 0.9.7 → 0.10.0 (new single-binary layout —
  Dockerfile copy block rewritten). tmux 3.8 still deferred (mise registry lag).
- **Upstream renamed the gateway s6 service `gateway-default` → `profile-gateways`.**
  Deployment docs/registry updated 2026-11-07.
- Containers recreated: `hermes`, `nowledge-mem`, `ollama`.

---


## 2026-11-02 — sync to upstream `30ee54ee`; clean 3-way merge across 4,293 commits

- **Merge commit**: `0a1530bb28e326eb0a93af68d305b323ace868fd` — "Merge upstream/main into fork (2026-11-02 sync)"
- **Upstream HEAD**: `kpokpxwr 30ee54ee` — "test(cron): the virtual-clock soak models run-now as an extra fire and admits 'missed' rows"
- **Upstream release**: `rc.1-v0.22.6` + daily `v0.22.5+canary.*` tags; `pyproject.toml` version still `0.0.0` → `v2026.9.24` (`0.21.5`) remains the install-stamp base.
- **Commits merged**: 4,293 (behind 4,293 → 0; ahead 32 → 33 with the merge)
- **GHCR digest**: `sha256:3b00a6977b0d24a1b12828cb68be6a7da9ee2d7edf6334a6a13e26dca48e566b`
  (locally built `hermes-agent-fork-test` `d9983e8d`, tagged + pushed)
- **Running version**: `v0.21.5+19628 (2026.9.24) · upstream 0a1530bb`
- **Pushed**: `git push origin main` → `9180920caa..0a1530bb28`

### Conflicts

**Zero**: Clean 3-way merge across 1,828 added files, 3,095 modified files, and 280
removed files. `jj resolve --list` empty; the `<<<<<<<` grep hits in the tree are
upstream source containing literal marker strings (`tools/file_operations_common.py`
conflict-block detector, test fixtures, docs). Merge-vs-upstream diff is strictly
the 9-file fork payload (+1,515/−6).

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard `_DATA_EXTENSIONS` ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids` in `agent/credential_pool_admin.py`) ✓
- All three `_JJ_CANDIDATES`/`_JJ2` lists keep `/usr/local/bin/jj` first
  (`kanban.py:523`, `:1418`, `:1575`) ✓
- install-stamp regenerated on disk to `0.21.5+19628` (gitignored, not committed) ✓

### Deployment impact (this pass)

- Pin bumps: tailscale/node/ollama index digests, nmem 0.10.103 → 0.10.112,
  mise 2026.10.25, agy 1.4.12, devin 3000.11.119, gh 2.103.3, nub 0.9.7,
  deno 2.9.8. tmux 3.8 still deferred (mise registry lag).
- New upstream capability: `tools/file_operations_common.py` surfaces unresolved
  merge-conflict markers to the model on read.
- Containers recreated and verified: `hermes`, `nowledge-mem`, `ollama`,
  `tailscale` (browser untouched). All s6 longruns up; all Overmind procs serving
  (HTTP 200 on 8081/8082/8083/1234/3000); tailnet CLI↔daemon byte-identical.

---

## 2026-10-19 — sync to upstream `cc6b1f29`; clean 3-way merge across 5,587 commits

- **Merge commit**: `bd880f0254da25b75792b3220763ff774eaf8b7e` — "Merge upstream/main into fork (2026-10-19 sync)"
- **Upstream HEAD**: `cc6b1f299b` — "fix(desktop): an unhinted project-tree lookup reads the live gateway's profile"
- **Upstream release**: `v0.22.2` release tag exists, but `pyproject.toml` version remains `0.0.0` → `v2026.9.24` (`0.21.5`) remains the install-stamp base.
- **Commits merged**: 5,587 (behind 5,587 → 0; ahead 30 → 31 with the merge)
- **GHCR digest**: `sha256:ff244753c6d3e9c95193d35335e330089edb196ff84ee05f5c4d96a6b545e3ec`
  (locally built `hermes-agent-fork-test` `a692befa`, tagged + pushed)
- **Running version**: `v0.21.5+15333 (2026.9.24) · upstream bd880f02`
- **Pushed**: `git push origin main` → `afc9e6ca35..bd880f0254`

### Conflicts

**Zero**: Clean 3-way merge across 2,558 added files, 2,840 modified files, and 142 removed files.
Merge-vs-upstream diff is strictly the 9-file fork payload.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard `_DATA_EXTENSIONS` (12 entries) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids`) present ✓
- jj symbol map: all three `def`s still in `kanban_db_workspace.py`; every
  `_JJ_CANDIDATES`/`_JJ2` list keeps `/usr/local/bin/jj` first ✓
- install-stamp regenerated on disk to `0.21.5+15333` (gitignored, not committed) ✓

### Deployment impact (this pass)

- Pin bumps: node `26-bookworm-slim` digest, ollama digest, tailscale digest,
  chromedp headless-shell digest, nmem 0.10.103, mise 2026.10.15, agy 1.4.2,
  devin 3000.11.111, direnv 2.38.2 (10-10 deferral cleared), pingap 0.16.1.
  tmux 3.8 still deferred (mise registry lag).
- All 5 containers recreated and verified healthy: `hermes`, `nowledge-mem`,
  `ollama`, `tailscale`, `browser`.

---

## 2026-10-10 — sync to upstream `1f711b27`; Browser Use CLI becomes default browser surface

- **Merge commit**: `c39f38ab95b29cc8510992381536129adfe84340` — "Merge
  upstream/main into fork (2026-10-10 sync)"
- **Upstream HEAD**: `1f711b275f` — "test(desktop): the source hand-off fixture
  installs its loopback transport once"
- **Upstream release**: `v0.21.6` tag exists but its `pyproject.toml` still reads
  `0.0.0` → `v2026.9.24` (`0.21.5`) remains the install-stamp base.
- **Commits merged**: 404 (behind 404 → 0; ahead 28 → 29 with the merge)
- **GHCR digest**: `sha256:ac9b923762af0d47a4a1217af088dafc9aefc6b6c7c4dba71fd403696d11b720`
  (locally built `hermes-agent-fork-test` `fc022181`, tagged + pushed)
- **Running version**: `v0.21.5+9744 (2026.9.24) · upstream c39f38ab`
- **Pushed**: `git push origin main` → `b6ec2221fe..c39f38ab95`

### Conflicts

**One**: `hermes_cli/kanban_db_workspace.py` — the late-bound import block at
EOF. Upstream kept `from hermes_cli import kanban_db as _kb`; the fork side adds
`from hermes_cli.kanban_db_notify import add_notify_sub`, which `_jj_notify`
calls (module present in merged tree). Resolved keeping the fork side.

Merge-vs-upstream diff is exactly the 9-file fork payload.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard `_DATA_EXTENSIONS` (12 entries) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids`) present ✓
- jj symbol map: all three `def`s still in `kanban_db_workspace.py`; every
  `_JJ_CANDIDATES`/`_JJ2` list keeps `/usr/local/bin/jj` first ✓
- install-stamp regenerated on disk to `0.21.5+9744` (gitignored, not committed —
  see 2026-10-08 mechanics note) ✓

### Deployment impact (this pass)

- Pin bumps: node `26-bookworm-slim` digest, ollama digest, nmem 0.10.99,
  mise 2026.10.7, agy 1.3.3, devin 3000.11.51, jj 0.46.0 (10-08 deferral
  cleared — now in mise registry). tmux 3.8 + direnv 2.38.2 still deferred.
- **New upstream behavior — Browser Use CLI is the default browser surface**:
  with `browser.backend` unset and `browser-harness` importable (it ships in the
  PM-sealed env), `is_browser_use_cli_mode()` is true and `browser_exec`
  (`tools/browser_use_cli.py`, `check_fn=is_browser_use_cli_mode`) replaces the
  whole `browser_*` toolset — the `_browser_cdp_check → False` log lines are
  correct gating, not a broken sidecar. The deployment's `browser.cdp_url`
  sidecar still backs `browser_exec` sessions. `browser.backend: off` in
  `config.yaml` restores the legacy tools if ever wanted.
- Zulip adapter (volume-side plugin) needed `python_dependencies:
  ["zulip>=0.9.0,<0.11"]` declared in `/opt/data/plugins/zulip/plugin.yaml` —
  the gateway's sealed PM env never had the SDK (Dockerfile installs it only
  into the unused base venv). Env rebuilt at boot → `✓ zulip connected`.

## 2026-10-08 — sync to upstream `38880bd2`; carried test patch absorbed

- **Merge commit**: `64a2471592` — "Merge upstream/main into fork (2026-10-08 sync)"
- **Upstream HEAD**: `38880bd2` — "fix(s6): read the supervised pid from
  s6-svstat -o, not the status line"
- **Upstream release**: `v0.21.6` tag exists now, but its `pyproject.toml` still
  reads `0.0.0` → `v2026.9.24` (`0.21.5`) remains the install-stamp base.
- **Commits merged**: 956 (behind 956 → 0; ahead 25 → 26 with the merge)
- **GHCR digest**: `sha256:8cea979a5e402185cec415c1c126df0c4d2f635157f038623dc5da21721ffd40`
  (locally built `hermes-agent-fork-test` `613394a9`, tagged + pushed)
- **Running version**: `v0.21.5+9337 (2026.9.24) · upstream 64a24715`
- **Pushed**: `git push origin main` → `7fda32aeba..64a2471592` (merge), then
  `64a2471592..d73ff9be93` (empty stamp-marker commit — see note)

### Conflicts

**One**: `web/src/components/ChatSessionList.test.tsx` (2-sided). Upstream
`eb6a3886f1` applied the same Button-mock typecheck fix our carried patch
`fdbc23daf0` did (identical props; theirs single-line, ours multi-line).
Resolved `:theirs` — **the carried patch is now fully absorbed; zero fork delta
on that file**. The 10-06 "drop when upstream fixes" condition is met.

Merge-vs-upstream diff is exactly the 9-file fork payload (+1,371/−5).

### install-stamp mechanics (learned this sync)

`install-stamp.json` is **gitignored upstream** (`.gitignore:278`, present before
this merge) and was never committed in fork history — the Oct-6 session's
`git ls-files` hit was stale index. It reaches the image anyway: the local
`docker build` context (`COPY --link . .`, not dockerignored) picks it up off
disk. The `d73ff9be` "chore: refresh install-stamp" commit pushed **empty**
because jj never tracks the ignored file — regenerate the stamp on disk before
building; don't commit it. Fork GHCR builds are local `docker push` (Actions
queued indefinitely — all disabled), so nothing else consumes the stamp.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`, kanban_db.py:115,
  validated :1234) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py:448` ✓
- lifecycle_guard `_DATA_EXTENSIONS` (:308, 12 entries; applied :1011) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids`,
  `agent/credential_pool_admin.py`) present ✓
- jj symbol map: all three `def`s still in `kanban_db_workspace.py`
  (`_jj_notify` :361, `_cleanup_workspace` :436, `resolve_workspace` :1041);
  every `_JJ_CANDIDATES`/`_JJ2` list (2 in `kanban_db_workspace.py`, 4 in
  `kanban.py`) keeps `/usr/local/bin/jj` first ✓
- Deployment-side pins also bumped this pass: mise 2026.10.4, agy 1.3.1,
  devin 3000.11.39, direnv 2.38.1, pingap 0.15.0, nmem 0.10.97, ollama +
  chromedp digest re-pins (deployment repo commit separately)

## 2026-10-06 — post-v2026.9.24 sync (+ carried web typecheck patch)

- **Merge commit**: `7232a0bfc367` — "Merge upstream/main into fork (2026-10-06 sync)"
- **Carried patch**: `fdbc23daf077` — "fix(dashboard): typecheck-clean
  ChatSessionList test mock (fork)". Upstream merged
  `web/src/components/ChatSessionList.test.tsx` today (`39ac8f2b`, touched again
  by `da1bf11`) with two errors the Docker web build's solution-builder
  typecheck rejects: bare `globalThis.IS_REACT_ACT_ENVIRONMENT` (TS7017) and
  `ghost`/`outlined`/`size` destructured off `ButtonHTMLAttributes` (TS2339).
  Fixed matching sibling-test conventions (globalThis cast + extended mock prop
  type). **Drop when upstream fixes the file.**
- **Upstream HEAD**: `04dc1c6e` — "fix(lint): stdin guard reads only real stdin
  settings; unbroker key generation leaves no partial file (review)"
- **Upstream release**: `v2026.9.24` remains the last tag with a real
  `pyproject.toml` version (`0.21.5`). Upstream's tag scheme changed: daily
  `v0.21.4+canary.<date>` + `rc.NN-v0.21.5` RCs — the `v20*` glob is dead.
- **Commits merged**: 1,018 (behind went 2,432 → 0 across yesterday+today)
- **GHCR digest**: `sha256:e1637299630c3b843b195b5ae25a4dfb6f369703e3ac71e37043724510300c25`
  (pushed `ghcr.io/cold-logic/hermes-agent:latest`)
- **Running version**: `v0.21.5+8379 (2026.9.24) · upstream fdbc23da`
- **Pushed**: `git push origin main` → `d93853918c..7232a0bfc3` (merge), then
  `7232a0bfc3..fdbc23daf0` (patch)

### Conflicts

None — clean merge (upstream touched ~1,200 files; zero overlap with the fork
payload). Diff of merge commit vs upstream tip is exactly the 9-file fork delta
(+1,302, incl. yesterday's CHANGELOG entry).

Bookkeeping note: `main` again arrived as a conflicted bookmark after fetch
(local tip `d9385391` vs upstream tip `04dc1c6e` vs stale `b4bf19d8`); resolved
by `jj bookmark set main -r d9385391` before creating the merge.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`, kanban_db.py:115) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py:448` ✓
- lifecycle_guard `_DATA_EXTENSIONS` (:308, 12 entries; applied :1011) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids`,
  `agent/credential_pool_admin.py:30,53`) present ✓
- jj symbol map: all three `def`s still in `kanban_db_workspace.py`; every
  `_JJ_CANDIDATES`/`_JJ2` list (6 sites — 2 in `kanban_db_workspace.py`, 4 in
  `kanban.py`) keeps `/usr/local/bin/jj` first. Line numbers drifted;
  `stages/02_fork_sync/references/fork-internals.md` in the deployment repo
  refreshed ✓

### Build notes

- Install stamp regenerated for `fdbc23da` — distance 8,379 from `v2026.9.24`
  (`0.21.5+8379`; counts upstream + fork commits since the tag — expected).
- First `docker build` FAILED at `frontend_build` (the upstream test-file
  typecheck above); rebuild after `fdbc23da` was clean.
- Same pass bumped deployment pins: node `26-bookworm-slim` digest
  (`3ffc19ea…`), ollama digest (`1bef6397…`), nmem 0.10.96, agy 1.3.0, devin
  3000.11.35. direnv 2.38.1 deferred (released same-day; mise aqua registry
  lag — `mise ls-remote direnv` topped at 2.37.1).

### Deployment impact

- `hermes`, `nowledge-mem`, `ollama` recreated; `tailscale`/`browser`
  untouched. All s6 longruns up, 6/6 overmind procs running, all gateway
  platforms (webhook/api_server/telegram/discord/mattermost/zulip) connected.
- New upstream behavior surfaced: `left_core_migration` auto-installs left-core
  plugins — `homeassistant` install denied by the root-owned
  `/opt/data/plugins` tree (run `hermes plugins install homeassistant` if HA is
  wanted). New `fallback_providers` validation warns the deployed config.yaml
  stores it as a quoted string (pre-existing; every reader ignores it).

## 2026-10-05 — post-v2026.9.24 sync

- **Merge commit**: `144e9f9b197d` — "Merge upstream/main into fork (2026-10-05 sync)"
- **Upstream HEAD**: `b4bf19d8148a` — "fix(desktop): Review scope tabs get their own row and a narrow dropdown"
- **Upstream release**: still `v2026.9.24` (Hermes v0.21.5) — no new tag; all
  commits are pre-release work since the tag
- **Commits merged**: 2,432
- **Previous sync**: 2026-09-30 (post-v2026.9.24 / v0.21.5+4924)
- **GHCR digest**: none — image built locally and tagged
  `ghcr.io/cold-logic/hermes-agent:latest` **but not pushed** this pass
  (build-local-only choice); registry `latest` still points at the 2026-09-30 image
- **Running version**: `v0.21.5+7358 (2026.9.24) · upstream 144e9f9b`
- **Pushed**: `git push origin main` → `a59b70ac12..144e9f9b19`

### Conflicts

None — clean merge despite the size (1,706 upstream files touched; zero overlap
with the fork payload). Diff of merge commit vs upstream tip is exactly the
9-file fork delta (+1,249).

Bookkeeping note: `main` arrived as a three-way conflicted bookmark after fetch
(local tip vs upstream tip vs the stale `f42f579c` position); resolved by
`jj bookmark set main -r <merge>` per the standard recipe.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`, kanban_db.py:115) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard data-file exclusion (`_DATA_EXTENSIONS`) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Upstream auth reset (`status_cleared_ids` in `agent/credential_pool_admin.py`)
  present — fork's redundant version stays retired ✓
- jj symbol map unchanged (still `kanban_db_workspace.py` + `kanban.py`); both
  `_JJ_CANDIDATES`/`_JJ2` lists keep `/usr/local/bin/jj` first ✓

### Build notes

- Install stamp regenerated for merge commit `144e9f9b` (distance 7,358 from
  `v2026.9.24`). `+7358` counts upstream + fork commits since the tag — expected.
- Same pass bumped deployment pins: mise 2026.10.3, agy 1.2.17, devin
  3000.11.31 (noncontiguous publish — 3000.11.30/.31 exist, neighbors 403),
  nub 0.9.6 (kept the native-ELF tree layout), nmem 0.10.95, ollama digest.

### Deployment impact

- Fork image `hermes-agent-fork-test:latest` (`9d7a249848c7…`) built locally,
  tagged `ghcr.io/cold-logic/hermes-agent:latest` locally — **not pushed to
  GHCR**; do `docker push ghcr.io/cold-logic/hermes-agent:latest` when ready
- Deployment image rebuilt (`e66228a25883…`), `hermes`/`nowledge-mem`/`ollama`
  recreated; all services healthy, gatekeeper active, gateway running under s6

---

## 2026-09-30 — post-v2026.9.24 sync

- **Merge commit**: `e4e9c07953a0` — "Merge upstream/main into fork (v2026.9.30 sync)"
- **Upstream HEAD**: `f42f579cf8` — "Merge pull request #128011 from rroverin/fix/escape-drift-newline-doubling"
- **Upstream release**: still `v2026.9.24` (Hermes v0.21.5) — no new tag; all
  commits are pre-release work since the tag
- **Commits merged**: 1,960
- **Previous sync**: 2026-09-26 (v2026.9.24 / v0.21.5)
- **GHCR digest**: `sha256:2c8fb6738e7950b06d1f915a1bf3b52b0f47cbeb0412fcdfdd74a231c628835a`
- **Running version**: `v0.21.5+4924 (2026.9.24)`

### Conflicts

None — clean merge.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard data-file exclusion (`_DATA_EXTENSIONS`) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓

### Build notes

- Install stamp regenerated for merge commit `e4e9c079` (distance 4,924 from
  `v2026.9.24` tag). `+4924` counts all upstream commits plus the fork-specific
  commits and merge commits — expected, see 2026-09-26 entry.
- Deployment-side issue: **nub 0.9.5's package layout changed** (mise now ships
  it as a native ELF binary tree `bin/{nub,nubx,nubr,nub-launcher-*}` +
  `runtime/` instead of the npm-backed `@nubjs/nub` JS launcher). The
  deployment Dockerfile's `NODE_PATH` wrapper scripts broke
  (`MODULE_NOT_FOUND`). Fixed by copying the tree to `/usr/local/lib/nub` and
  symlinking `bin/{nub,nubx}` into `/usr/local/bin`. Fixed in deployment repo,
  not this fork.

### Deployment impact

- Fork image built locally, tagged `ghcr.io/cold-logic/hermes-agent:latest`
  locally, then pushed to GHCR (no Actions credits)
- Deployment image rebuilt, `hermes` container recreated
- All containers healthy

---

## 2026-09-26 — v2026.9.24 sync

- **Merge commit**: `4c51473059c9` — "Merge upstream/main into fork (v2026.9.26 sync)"
- **Upstream HEAD**: `e29517479e` — "refactor(onboarding): ask for the plain intro once"
- **Upstream release**: `v2026.9.24` (Hermes v0.21.5)
- **Commits merged**: 4,409
- **Previous sync**: 2026-09-22 (v2026.9.21 / v0.21.4)
- **GHCR digest**: `sha256:212e24cd265d6600e1edeb517fd04ef34d5aa30e0a8ecb2d3797d5d90c887131`
- **Running version**: `v0.21.5+2961 (2026.9.24)`

### Conflicts (1)

- `pyproject.toml` — Upstream restructured all dependency pins with
  `python_version >= '3.14'` markers. Resolved by taking upstream side
  (`:theirs`). The fork's `cryptography==50.0.1` and `certifi==2026.5.20`
  were already matched by upstream's new structure.

### Fork-specific changes verified surviving

- jj workspace kind (`VALID_WORKSPACE_KINDS` includes `"jj"`) ✓
- `HERMES_HOME_MODE=0710` in `service_manager.py` ✓
- lifecycle_guard data-file exclusion (`_DATA_EXTENSIONS`, 12 extensions) ✓
- GHCR publishing workflow (`.github/workflows/docker-publish-fork.yml`) ✓
- Auth reset fix — fully absorbed by upstream natively as `status_cleared_ids` ✓

### Build issues encountered and fixed

1. **`pyproject.toml` version is now `0.0.0`** — Upstream moved to deriving
   the runtime version from git tags via `hermes_cli/version_info.py` and
   build-time `install-stamp.json`, instead of a static `pyproject.toml`
   version. Generated a stamp before building:
   ```
   python3 scripts/write_install_stamp.py --output install-stamp.json \
     --commit <sha> --base-version 0.21.5 --distance <N> \
     --source ci --distribution docker --update-mechanism external
   ```

2. **`/usr/local/lib/node_modules` missing** — The new base image no longer
   has this directory (Node.js is now baked in differently). Fixed by adding
   `mkdir -p /usr/local/lib/node_modules` before the npm copy step in the
   deployment Dockerfile.

3. **`uv` not on PATH during build** — uv moved to
   `/opt/hermes/tools/uv-*/uv` in the base image. Fixed both `uv pip install`
   calls in the deployment Dockerfile to use the full glob path.

### Deployment impact

- Deployment Dockerfile required fixes (see above)
- Fork image built locally and pushed directly to GHCR (no Actions credits)
- Deployment image rebuilt, `hermes` container recreated
- All containers healthy

---

## 2026-09-22 — v2026.9.21 sync

- **Merge commit**: `1eeb87493a80` — "Merge upstream/main into fork (v2026.9.22 sync)"
- **Upstream HEAD**: `969872ebaa` — "fmt(js): `npm run fix` on merge (#118897)"
- **Upstream release**: `v2026.9.21` (Hermes v0.21.4)
- **Commits merged**: 3,089
- **Previous sync**: 2026-09-18 (v2026.9.18 / v0.21.3)
- **GHCR digest**: `sha256:7ad94123c1c817224b12f1d8fb8351e57778c20bd37c495733c92762a9bd7a34`
- **Running version**: `v0.21.4 (2026.9.21)`

### Conflicts (0)

Clean merge — no conflicts.

### Fork-specific changes verified surviving

- jj workspace kind ✓
- HERMES_HOME_MODE=0710 ✓
- lifecycle_guard (12 extensions) ✓
- GHCR workflow ✓

---

## 2026-09-18 — v2026.9.18 sync

- **Merge commit**: `05424d07d8` — "Merge upstream/main into fork (v2026.9.18 sync, 2194 commits)"
- **Upstream HEAD**: `27a30d8515`
- **Upstream release**: `v2026.9.14` (Hermes v0.21.3) — no new tag since
- **Commits merged**: 2,194
- **Previous sync**: 2026-09-14 (v2026.9.10 / v0.21.1)
- **GHCR digest**: `sha256:4ed2c302d4147d29f9df0f7ff87c71719a42e535c8037fadc4af1c6b8fb620c5`
- **Running version**: `v0.21.3 (2026.9.14)`

### Conflicts (2)

- `tests/hermes_cli/test_auth_profile_fallback.py` — Upstream deleted this
  test (replaced by `test_auth_profile_isolation.py` with opposite behavior:
  profiles now fail closed instead of falling back to root auth, per #111724).
  Accepted upstream deletion; fork's test was testing removed behavior.
- `uv.lock` — Took upstream version.

### Fork-specific changes verified surviving

- jj workspace kind ✓
- HERMES_HOME_MODE=0710 ✓
- lifecycle_guard (12 extensions) ✓
- GHCR workflow ✓
- Auth reset fix — absorbed by upstream natively as `status_cleared_ids` ✓

### Notes

- Auth reset fix (`clear_status_ids`) was fully absorbed by upstream,
  restructured into `agent/credential_pool_admin.py` with `status_cleared_ids`.
  The fork's version is now redundant.
- All 36 upstream-inherited GitHub Actions workflows disabled to avoid
  burning credits with no available runner. Fork's own publish workflow
  also disabled (local build + push used instead).

---

## 2026-09-14 — v2026.9.10 sync

- **Merge commit**: `c0f9f4b0` — "Merge upstream into fork (v2026.9.10)"
- **Upstream release**: `v2026.9.10` (Hermes v0.21.1)
- **Commits merged**: ~1,313
- **Running version**: `v0.21.1 (2026.9.7)`

### Notes

- Initial fork merge tracked in this deployment's history.
- Fork-specific commits: jj workspace integration, auth reset fix,
  HERMES_HOME_MODE=0710, GHCR workflow, lifecycle guard data-file exclusion.
