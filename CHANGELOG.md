# Changelog

All notable changes to `prometheux` (the `px` CLI) are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Because the public contract is the command-line surface (commands, flags, output),
a breaking change is a removed/renamed command or flag, or an output change that
would break a script.

## [Unreleased]

<!-- Add entries here as you merge. On release, rename this heading to the new
     version and open a fresh [Unreleased] section above it. The release workflow
     publishes the matching section as the GitHub Release notes. -->

## [0.6.1] - 2026-12-23

### Added
- `px apply --confirm-impact` saves a concept the platform refused because the new version
  drops or renames columns other concepts read; `px apply --override-global` lets a project
  concept replace the global concept of the same name. Without them, `px apply` stops on such
  a refusal with the platform's message and names the flag that confirms it.

### Changed
- Requires `prometheux_chain>=0.5.1`, which takes these confirmations on `save_concept` and
  reports such a refusal as `ConceptConflictError` (with its code and the concepts that would
  break) instead of a raw `HTTP Error 409`.

## [0.6.0] - 2026-12-07

### Added
- `px logout` deletes the credentials `px login` stored. `--revoke` also revokes the token on
  the platform; if that fails, the credentials are kept and the command exits 1.

## [0.5.0] - 2026-12-05

The platform now calls ontologies **projects** everywhere a user sees them. `px` follows,
with no aliases for the old names. Requires `prometheux_chain>=0.5.0` and a platform that
serves `/api/v1/projects`.

### Changed
- `px list ontologies` is now `px list projects`.
- `--ontology` is now `--project` on `px list concepts`, `px list context`,
  `px context search` and `px context pull`. On `px plan`, `px apply`, `px run` and
  `px show`, `-o/--ontology` is now `-p/--project`.
- The `ONTOLOGY_ID` argument of `px policy`, `px snapshot`, `px app` and `px query` is now
  `PROJECT_ID`, and `px pull` / `px delete` take `PROJECT`. Messages, help and the command
  reference that `px skill install` gives AI agents say "project".
- Context notes are listed with scope `project`, the value the platform now speaks, so
  `px pull` and `px context apply` no longer translate it to `ontology`.

### Unchanged
- The workspace layout: `ontologies/<slug>/`, the `ontologies:` list in
  `prometheux.workspace.yaml`, the `ontology:` block of `prometheux.yaml` and
  `ontology/schema.yaml`. Existing workspaces pull, plan and apply as before.
- "Ontology schema" keeps its name: it is the graph of node and edge types, not the
  project.

## [0.4.6] - 2026-10-21

### Fixed
- A large `px test --jobs` run over some networks no longer loses cases to "timed out
  after 300.0s" while the platform had already answered them. Requires
  `prometheux_chain>=0.4.12`, which keeps connections alive during an evaluation and
  tries again a connection that does not open.

## [0.4.5] - 2026-10-21

### Fixed
- The command reference that `px skill install` gives AI agents (Claude Code skill and
  Cursor rule) now covers every command. 37 were missing: `px show`, `px query`, `px list`,
  `px search`, `px policy`, `px snapshot`, `px app`, `px datasource`, `px compute`,
  `px template`, `px playbook`, `px skill install`, and `px context pull` / `search`.
  It also documented `-p/--ontology` where the flag is `-o/--ontology`, and it was missing
  `px apply --no-context`, `px run --run-mode` and `px validate --online`. A test now fails
  whenever a command or flag is missing from the reference, or the reference names one that
  does not exist.
## [0.4.4] - 2026-10-21

### Fixed
- The command reference that `px skill install` gives AI agents (Claude Code skill and
  Cursor rule) now lists `px test` and `px stop`. Until now an agent using the px skill
  did not know either command existed.

## [0.4.3] - 2026-10-20

### Added
- `px stop EXECUTION_ID` stops one suite's evaluations on the platform and leaves other
  users' running; `px stop --all` stops everything on the workspace.
- `px test --execution-id ID` names the suite for `px stop` (default: a new id per run).

### Changed
- Ctrl-C on `px test` stops the suite's evaluations on the platform too, so the cases already
  sent return at once instead of occupying the engine until they finish.
- Requires `prometheux_chain>=0.4.11`, which adds `execution_id` and `stop_evaluation()`.

## [0.4.2] - 2026-10-19

### Changed
- `px test --jobs N` is lowered, with a notice, to how many evaluations the workspace runs
  at once, when the platform reports it; past that, cases would only wait their turn.
- Requires `prometheux_chain>=0.4.10`, which adds `evaluation_status()`, the call that reads
  that capacity from the platform.

### Added
- `px test --replicas` says when a worker is not starting, with the platform's reason
  (for example `FailedMount`), and when the platform replaces a worker that was stuck.

## [0.4.1] - 2026-10-19

### Fixed
- `px test --jobs N` with N above what the workspace runs at once (24 engine calls) no
  longer reports the refused cases as failed: each one waits and is sent again, for up to
  `ENGINE_BUSY_RETRY_SECONDS` (default 120; 0 restores the old behaviour).

### Changed
- Requires `prometheux_chain>=0.4.9`, which retries those refusals.

## [0.4.0] - 2026-10-18

### Added
- `px test --jobs N` runs N cases at the same time; results still print in case order.
- `px test --replicas N|auto` runs N engine workers beside your compute machine for the
  length of the suite and spreads the cases across them, removing them afterwards (also on a
  failure or Ctrl-C). `auto` picks one per 10 cases, up to the platform cap.
  `--replicas-timeout` bounds the wait for them to start; `--keep-replicas` leaves them running
  until they have been idle for 10 minutes. Each worker is billed at the machine's hourly
  rate, and `px test` prints the cost when they start. Engine workers are in preview and
  enabled on selected workspaces only.

### Changed
- Requires `prometheux_chain>=0.4.8`, which adds the engine-workers calls.

## [0.3.9] - 2026-10-18

### Added
- `px test` unit-tests Vadalog programs on the platform engine. Give it a program and
  `--expect PRED=CSV`, a natural-language `--question` and `--expect-csv`, or a folder of
  `*.test.yaml` cases; it compares each expected predicate in `exact` or `contains` mode,
  exits 1 on a failed check, and can write `--json` or a `--junit-xml` report for CI. Needs
  `prometheux_chain` 0.4.4, which adds the `check_program` / `check_question` it runs on.
- The ontology's `description` round-trips. `px pull` writes it into the manifest's
  `ontology` block, `px apply` sets it on a created ontology and updates it on an
  existing one, and `px plan` shows the change. A manifest without a description
  leaves the live one alone; an empty string clears it.

### Removed
- **Breaking: `px` now requires a platform with the ontology file-tree endpoints.**
  Support for pre-rename servers is gone: the CLI reads only `ontology_id` /
  `ontologies_*` / `definition`, never the older `project_id` / `projects_*` /
  `rules` spellings. Point `px` at an older platform and `px pull` stops with a
  message telling you to update it — it no longer silently does something
  different. Stay on `px` 0.3.x if you need to talk to one.
- The reshape engine (`prometheux_cli/reshape.py`) is deleted. The server builds
  the tree now, so a second implementation here could only drift from it. Its
  test suite moved to `jarvispy` alongside the engine that survived.

### Changed
- `px pull` asks the server to build the file tree (`POST /ontologies/export-tree`)
  and just writes the files down. A pull and an ontology exported from the web app
  are byte-for-byte the same tree, so a workspace can be handed between terminal
  and browser without either side re-serializing it differently.
- `px pull` reaches `/export-tree` through `prometheux_chain.export_tree`, so it
  needs `prometheux_chain` 0.4.3 or later. The ontology's context notes are still
  pulled the 0.3.5 way, seeding `.px/context-state.json`; the server's copy of them
  in the tree is skipped so the notes are not listed twice.
- Concept positions (0.3.8) now come from the server's tree as well. A platform
  whose export predates them pulls concepts without a `position`, so `px plan`
  reports no position change and `px apply` sends none.

### Fixed
- `px validate` accepts `refreshMode` on a concept's meta and context files, with
  the platform's three values: `default`, `checkpoint` (frozen) and `always`
  (rebuilt wherever a run reaches it). The platform writes it into an exported
  tree for any concept not on the default mode, and these schemas reject unknown
  keys, so a tree carrying it failed validation.

## [0.3.8] - 2026-10-05

### Fixed
- `px pull` now writes each concept's explorer order (`position`) to its meta
  file, and `px apply` sends it back. Previously `position` was treated as
  server-derived state and dropped, so a pull/apply round trip recreated
  concepts in dependency order and lost the order set in the UI. `px plan`
  reports a changed position as a metadata update.

## [0.3.6] - 2026-09-11

### Changed
- Remaining `px` commands that called JarvisPy REST directly (`rest_data` / raw `_request`)
  now go through `prometheux_chain`. A backend route add/remove/rename can no longer
  bypass the SDK wrapper.

## [0.3.5] - 2026-09-07

### Fixed
- `px pull` now captures the ontology id and name from the current export wire format
  (`ontology_id` / `ontologies_*` — the project → ontology rename). Previously it read the
  old `project_id` / `projects_*` names, so a pulled manifest got an empty id and a wrong
  name; re-applying it failed to match the ontology on the account and created a duplicate.
- Context-state keys (`.px/context-state.json`) are now written with posix path
  separators, so a workspace's context round-trips across operating systems (a state
  file seeded on Windows matches when applied on macOS/Linux and vice versa).
- `px context apply` now heals stale idempotency state: when a note's id in
  `.px/context-state.json` no longer exists on the server (the ontology was deleted
  and recreated, or the note was deleted), the note is re-created instead of being
  skipped or PATCHed against a dead id. Only heals when the server listing succeeds,
  so a transient fetch error never drops a live note.

### Added
- `px pull` also pulls the ontology's project-scoped context notes into
  `ontologies/<slug>/context/`, seeding `.px/context-state.json` so the next
  `px context apply` reports no changes.
- `px context pull` pulls global (workspace-scoped) context notes into `./context/`;
  `--ontology <id>` additionally pulls that ontology's project-scoped notes.

### Changed
- `px apply` now also applies the **project-scoped context** of the ontologies it
  applies, so "apply the ontology" means everything ontology-related — concepts,
  datasources, schema, apps, AND that ontology's context notes/links. The
  workspace-global context layer is still applied separately with `px context apply`.
  Pass `--no-context` to skip. Pruning of context on apply follows `--prune` and is
  bounded to the applied ontologies' own manifests (never global or other ontologies).

## [0.3.1] - 2026-09-01

### Fixed
- `px apply` recognizes the `ontologies_*` export table (project → ontology rename), so an existing ontology is updated instead of treated as missing.
- `px apply` inlines `annotations.param_annotations` (`@param`) into the saved definition so `${date_from}` / `${site}` concepts can run.

## [0.3.0] - 2026-08-26

### Removed (breaking)
- Dropped the `user` / `organization` ontology scope axis everywhere. The organization
  scope was never implemented end-to-end — every ontology was resolved against your own
  identity regardless of the value — so it only ever added a flag to pass and a field to
  keep in sync. Teams (server-side sharing) is the supported way to give someone else
  access to an ontology.
  - Removed the `--scope` flag from `px pull`, `px delete`, `px status`, `px query`,
    `px search concepts`, and `px template import`. Scripts passing it now fail with
    "no such option"; delete the flag.
  - Removed the `ontology.scope` key from `prometheux.yaml`. It is no longer accepted:
    manifests are validated with `additionalProperties: false`, so a leftover
    `scope:` line is now a validation error. Delete that one line from each manifest —
    or re-run `px pull` to regenerate it.
  - `px init` scaffolds manifests without a `scope:` key.
  - The context-note `--scope global|project` flag on `px list context` and
    `px context apply` is a **different** axis and is unchanged.
- Requires `prometheux_chain>=0.4.0`, which drops the same axis from the SDK.

## [0.2.0] - 2026-08-13

### Changed (breaking)
- Renamed the top-level `project` concept to `ontology` throughout the CLI. This is a
  breaking change to the command surface and the on-disk format (hard cutover, no
  back-compat):
  - `px pull PROJECT` → `px pull ONTOLOGY`, `px delete PROJECT` → `px delete ONTOLOGY`.
  - `-p, --project` → `-o, --ontology` on `plan` / `apply` / `run` / `show`.
  - On-disk layout `projects/<slug>/` → `ontologies/<slug>/`; workspace key `projects:` →
    `ontologies:`; manifest block `project:` → `ontology:`; the ontology schema-graph key
    `ontology:` → `ontologySchema:`; `project.schema.json` → `ontology.schema.json`.
  - Existing workspaces must be re-pulled (or their manifests/paths migrated by hand).
  - Backend-wire terms are unchanged: export fields `project_id`, the context-note scope
    value `project`, and app-definition `project` references.

### Added
- `px list` — list ontologies, apps, datasources, context, and concepts.
- MCP-parity commands so the CLI is a full alternative to the MCP connection:
  - `px snapshot` — list / create / restore / delete ontology snapshots.
  - `px policy` — list / get / create / update / delete / trigger / runs (schedules).
  - `px template` — list / import catalogue templates.
  - `px datasource` — preview / delete (disconnect) a data source.
  - `px app` — publish / unpublish an app.
  - `px query` — read-only SQL SELECT over a populated concept.
  - `px search concepts|company` — semantic concept search + company knowledge base.
  - `px context search` — semantic search over context notes.
  - `px playbook` — list / show the platform's skill playbooks.
  - `px compute catalog|provision|remove` — machine lifecycle beyond start/stop.
  - `px validate --online` — server-side Vadalog validation of each concept body.

## [0.1.0] - 2026-08-12

Initial public release.

### Added
- `px init` / `px validate` — scaffold a workspace and validate it **fully
  offline** (no platform, no SDK).
- Platform verbs over REST: `px login`, `px pull`, `px plan`, `px apply`,
  `px run`, `px status`, `px delete`, `px context apply`.
- Files-first workspace model: concepts, datasources, ontologies, apps, and the
  context/notes layer authored as files with JSON Schema `$schema` references.
- `px skill install` — installs the authoring skill from the bundled schemas +
  curated prose (targets: Claude global, Claude project, Cursor rule); no repo to
  clone and always matches the installed `px`.
- Generated `AGENTS.md` authoring reference (schema-derived).
- Install scripts: `install.sh` (uv → pipx → pip) and `install.ps1` (native
  Windows), plus a hashed `requirements.lock`.

### Security
- Proxy/CA aware: OpenLineage emit honours `REQUESTS_CA_BUNDLE` /
  `CURL_CA_BUNDLE` / `SSL_CERT_FILE`.
- Release supply-chain: CycloneDX SBOM, SHA256 checksums, and Sigstore
  build-provenance attestation published with every release; PyPI publishing via
  Trusted Publishing (OIDC), no stored token.

[Unreleased]: https://github.com/prometheuxresearch/prometheux-cli/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/prometheuxresearch/prometheux-cli/releases/tag/v0.1.0
