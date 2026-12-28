# AFS migration review and source preservation

On 2026-12-28 Alvaro approved the v7 privacy-classifier proposal below. The
reconciliation incorporates current `main` and applies the proposal with one
portability correction. The classifier reads the canonical URL from CodeMeta and
checks its pinned SHA-256 digest before comparing the Git remote. This keeps the
source boundary independent of runtime origin, environment overrides and altered
metadata. The November receipts and their approval hold are historical evidence.
The approval covers the source classifier. Existing client permissions still
govern Drive, and the final checks use only isolated source and fixtures.

Reviewed migration head: `4cb656d62ebc66191c760a963267be371f778d41`.
Fresh remote main: `4ae3173eda48bb58e5ed5cc7eebc4fc2eebfdbb9`.
The isolated migration checkout owns these corrections. Existing primary and
installed runtime assets were not edited. This is repository source work;
no private Drive ingestion, deployment or installed-client acceptance is claimed.

## Resulting behavior

- Selected subdirectories inherit applicable ancestor guidance and declared
  modes up to their repository boundary. YAML/table `native` declarations work.
  External, broken or cyclic instruction links are unresolved; legitimate
  links within the same owner remain supported. Guidance is not raw intake.
- Credentials remain ephemeral under the existing root rule. Originals and
  derivatives must be inspected before external preservation; flagged or
  uninspectable sources remain local and blocked. Existing local legacy queues
  have an explicit preserve/catalog/compile migration path.
- Markdown metadata goes into a separate derivative. Web response bytes and
  effective URLs are preserved separately; unique per-capture directories avoid
  filename collisions and midnight mismatches. The standard-library HTML helper
  prepares a distinct URL-context derivative while keeping originals untouched,
  respecting the first active base element and ignoring inert template content.
- Architecture guidance consistently names `ARCHITECTURE.md`; living decisions
  have one `decisions/` owner linked from the nearest owner README. System and
  engineering profiles, all three client manifests, marketplace and generated
  discovery metadata advance together to 3.2.0.
- The inherited PaaS audit failure was a false asset claim in its skill text.
  That text now states the actual absence of bundled executable helpers. The
  next rule audit exposed its missing entry in the cloud routing row; that row
  now includes the already-registered skill under the unchanged cloud gates. No
  validator, CI configuration or dependency was changed to hide the failure.

## Existing review comments

| Comment | Disposition |
| --- | --- |
| 4238930441 | Ancestor guidance and mode inheritance corrected. |
| 4238930443 | YAML/table native declarations recognized. |
| 4238930446 | Dependent architecture guidance aligned. |
| 4238930453 | Existing ephemeral-credential rule enforced before uploads. |
| 4238930455 | Original response capture and effective-URL context retained. |
| 4239035044 | Fresh vendor documentation contradicts the older bundled snapshot's restrictive interpretation; existing tool grants remain unchanged. |
| 4239035054 | Original Markdown bytes remain untouched. |
| 4239035060 | Existing local intake is included in the migration workflow. |
| 4239035069 | Decision reference and template use one living owner/navigation. |
| 4239035075 | Affected plugin versions and generated metadata align. |

The current [Claude Code skill permission contract](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill),
read on 2026-11-18, describes `allowed-tools` as turn-scoped preapproval.
Unlisted tools still use normal client permissions. Both command fields are
byte-identical to the reviewed head; no Drive tools were preapproved, no server
was enabled, and no client policy was changed. Older restrictive hosts remain
unverified and missing/denied capabilities stay explicit blockers. The bundled
historical vendor snapshot is retained unchanged.

Current [Defuddle CLI source](https://github.com/kepano/defuddle/blob/main/src/cli.ts),
[Node integration](https://github.com/kepano/defuddle/blob/main/src/node.ts) and
[base resolver](https://github.com/kepano/defuddle/blob/main/src/defuddle.ts) were
inspected as data. Local-file CLI input lacks the page URL; the separate base
context restores relative-link context, but does not restore site-specific API
extractor selection. Original/effective URLs remain provenance. Unsupported
decoding or unavailable extraction remains a stated gap.

## Verification and limits

Integration remains blocked. The final privacy diff-classifier still
blocks six reviewed source paths: deleted `BRAIN.md`, root `GAPS.md`,
`REFERENCES.md`, `SOURCES.md`, and the two changed canonical Cursor manifests.
The root names lack source classification, while a broad `.cursor` runtime
substring wins before the existing manifest-source allowance. This is not a
reason to skip the gate. Because expanding source classification changes a
privacy boundary, the user must authorize the exact policy correction first.

The current [unapplied proposal, v7](classifier-git-scope-proposal-v7.patch)
changes only `scripts/skillctl.py` and `scripts/tests/test_skillctl.py`. It admits
the four named AFS records and registered Cursor manifests only in this tool's
own source checkout, with matching Git top-level and exact canonical origin
`alvarovillalbaa/plugins`, independent of runtime-derived package identity.
Runtime copies, source aliases, missing provenance and unreadable inputs fail
closed. This is local provenance checking, not remote ownership attestation.

It also scans both compared Git blobs for every otherwise admitted changed
source path. Disabling rename collapsing includes both old and new paths, so
removed secrets cannot disappear behind a public destination or working copy.
Existing private-content patterns and ordinary source/provenance classification
remain in place. These patterns are a heuristic, not a comprehensive secret or
personal-data detector.

[V7 verification](classifier-git-proposal-verification-v7.json) passes 27
synthetic positive/negative cases and seven proposed unit methods, including
deleted/renamed credentials, copied-tool missing/wrong origins and fresh copied
CLI startup. It classifies
all 74 compared source endpoints at `8e7248e` against the pinned main above;
subsequent audit-only changes require a fresh final check after authorization.
The exact patch SHA-256 is
`6f9cbcd7c1bd74da229ea692436f9981ee82bcf2d43738ebfbc17f59339945a5`.
The active classifier and unit file remain byte-identical to their recorded
inputs. Neither application, publication nor integration bypasses the existing
privacy gate. This patch requires explicit user authorization under the current
AGENTS safety gate for security changes, then native checks and exact-head CI.
The [generator](prepare_classifier_proposal.py) executes the candidate in memory
and disposable source fixtures, which it cleans; it never edits active code.
Apply zero-context hunks only with `--unidiff-zero` and exact input hashes.

Earlier experiments remain evidence, not approved alternatives:

| Version | Result and retained evidence |
| --- | --- |
| 1 | [Rejected](classifier-proposal-verification.json): runtime aliases, copied tools and removed/unreadable bytes escaped its 26-case coverage. Exact raw patch is base64 in that record and commit `8e7248e`; its blank unified-diff context was format data. |
| 2 | [Superseded](classifier-git-proposal-verification-v2.json): Git-byte scan added; proposed test coverage then expanded. |
| 3 | [Rejected](classifier-git-proposal-verification-v3.json): rename detection omitted removed source bytes. |
| 4 | [Rejected](classifier-git-proposal-verification-v4.json): renamed bytes covered, but executable location alone admitted a copied tool in an unrelated repository. |
| 5 | [Rejected](classifier-git-proposal-rejected-v5.json): missing Git/origin raised an uncaught process error in the six-method run. The next candidate catches that failure and denies classification. |
| 6 | [Rejected](classifier-git-proposal-verification-v6.json): its origin allowlist derived the expected owner from the same runtime origin being checked. V7 binds these exceptions to the fixed package owner. |

Each numbered `.patch` preserves its exact candidate. None was applied.
The [fresh-process ablation](classifier-copied-startup-ablation-v7.json)
reproduces the v6 defect by changing only the fixed owner to a runtime-derived
identity: the unrelated copied CLI then exits zero and admits its source record.
V7 exits one and blocks it. Both owned fixtures were removed; active code was
never overwritten.

- [Baseline regressions](baseline-regressions.json) preserve six expected failures
  across nine test methods/subcases on the old source, with zero test errors.
  The old module was loaded only in the verifier process; source files were
  never overwritten. Recipe execution used disposable fixtures only.
- [Initial bundled contract run](contract-suite.json) passed all 25 test files
  before the later URL-context helper was added. Final checks are recorded
  separately rather than rewriting that earlier evidence.
- Five independent lenses reviewed compliance, bugs, history, prior comments
  and inline promises. They preserved all six moved audits byte-for-byte and
  identified the additional instruction-link and web-capture cases addressed here.
- The initial metadata check exposed four remaining old Codex/Cursor versions;
  these manifests were aligned. Preliminary static failures also recorded the
  then-unwritten audit README and new helper's missing executable bit. Those
  attempts remain in [the preliminary check receipt](static-checks.json).
- [The subsequent verification](final-verification.json) passed all 25 bundled
  contract files, 357 reported test methods, and all other checks except the
  newly unmasked PaaS routing omission. That failure is retained; the routing
  correction is checked separately without replaying unchanged code tests.
- [The post-routing attempt](post-routing-checks.json) confirmed the rule
  correction and exposed the consequent generated catalog/graph drift. Both
  artifacts were regenerated with their canonical scripts. The published
  receipt redacts only the absolute checkout prefix; the exact private receipt
  remains in local Mac-cleanup preservation evidence.
- [Final acceptance](accepted-checks.json) passes the complete native skill
  validator and generated discovery/graph checks, including all 147 skills,
  49 command contracts, 26 agents and seven rule sets. All tested Python/shell
  hashes still match the 25-file, 357-test contract run; only routing docs and
  their generated metadata changed after that run.
- Local fixtures do not prove real Drive authorization, live provider behavior,
  browser extraction, an installed Defuddle/Claude integration, full workspace
  migration or artifact restoration. Defuddle is unavailable locally and was
  not installed. Current hosted results belong to the exact-head GitHub checks
  on [PR #1](https://github.com/alvarovillalbaa/plugins/pull/1).

The existing publication target file has no active mappings. No mirror target,
publish workflow, permission, dependency or production setting was changed.

The external `no-mistakes` skill was unavailable in the inspected local skill
roots. This review uses the repository-native checks and five independent
lenses; it does not claim that external pipeline ran. Its documented optional
installation command is
`python3 scripts/install-external-skills.py --skill no-mistakes --agent codex`.
No skill or dependency was installed for this cleanup.

## Harness failure registers: source fix prepared

The backend AFS follow-up exposed a separate source-owned auditor mismatch:
failure-tracking points recognized only root REGRESSIONS/FRICTION, ignoring
populated GAPS and docs/fixes. The narrow source correction recognizes the
current owners, retains legacy behavior and the single two-point maximum,
reuses placeholder filtering and excludes records resolving outside the owner.
Only the reusable auditor and its focused tests change; no backend vendored,
installed cache, sync script, CI gate or privacy classifier was edited.

[Verification](harness-failure-tracking-followup.json) records 11 new behavior
cases, 16 focused harness methods and the complete 26-file/368-method plugin
run, with graph/discovery and whitespace checks passing. Two modern-owner
cases fail against the original auditor loaded in memory and pass against the
fixed source. Owned fixtures were removed. Read-only peer reviews found no
introduced blocker at confidence 80 or above.

This correction is local and unpublished. The existing privacy approval hold
and exact v7 proposal remain unchanged. Backend distribution still needs a
reviewed mapping from legacy skill names that preserves local corrections;
no blind synchronization, install or backend readiness score is claimed.
