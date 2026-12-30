# Self-check — Cleanup audit round (#8/#9/#13/#15/#16/#17/#18/#20)

Date: 2026-12-31 (Asia/Shanghai). Worker: `orca_session_id:1233111a-15ac-4e85-a744-afc1ffb794d9`.
Task: `task_5637367e8f6e` · dispatch `ctx_af71c0eed066`.
Branch: `AlexCHONG8/summed-site-refresh` @ base `dc875f33ef9d7feb289eb9edc6606e57af3b495a` (= origin/main).
Worktree: `/Users/alexm5/orca/workspaces/09_Website/guitarfish`.

## Gate 1 — Plan on disk

- Plan: `plans/2026-12-31-cleanup-website.md` (11 reproducible acceptance criteria, decisions, risks, explicit out-of-scope).
- Hard rules honored: `/Users/alexm5/Summed/09_Website/AGENTS.md` read (gitignored, never staged/committed); `tools/check_site.py` gate not weakened; external terminology rule (`~/Summed/00_Executive-Assistant/rules/product-terminology.md`) not edited; unannounced token never written in new files (always `FORBIDDEN[0]`).
- Case-collision fix applied after commit A: `bash tools/fix-case-collision.sh` → `CASE-COLLISION: OK (3 pairs clean)`; `contact` / `cn/contact` / `ru/contact` on disk lowercase; skip-worktree count = **3** (`Contact/index.html`, `cn/Contact/index.html`, `ru/Contact/index.html`).

## Gate 2 — Tests first / RED evidence (`docs/cleanup-20261231/`)

| Audit item | RED / before evidence | After evidence |
|---|---|---|
| #8 public fixture exposes `FORBIDDEN[0]` | `fixture-before.txt` (repo fixture present + staging HTTP 200); `checker-test-red.txt` | Fixture deleted; `test_check_site.py` builds temp fixture from `check_site.FORBIDDEN[0]` / `[-1]` and asserts repo fixture absent; `checker-test-after.txt` (5 tests OK) |
| #9 CN/RU vs gate | `localized-forbidden-before.txt`, `localized-terms-before.txt`, `terms-before.txt` | `terminology-decision.md`, `localized-forbidden-after.txt` (0), `localized-terms-after.txt`, `c09-before.txt` → `c09-after.txt` |
| #13 contrast | `contrast-before.txt` (`#0080C0` 4.33/4.18/3.80, `#B8651A` 4.27), `contrast-red.txt` (rendered `low-contrast` 3.8:1) | `contrast-after.txt` (all used combos ≥ 4.5), `contrast-rendered-after.txt` (`DONE runs=114 fail=0`), `contrast-green-keypages.txt` |
| #15 dates | `dates-before.txt` | `dates-after.txt` (site-wide count 0) |
| #16 bare `Dual Chamber` | `terms-before.txt` (60 title-case occurrences) | `terms-after.txt` (0), `c09-after.txt`, GEO C09 PASS |
| #17 contact form | `contact-form-red.txt` | `contact-form-after.txt` (6 Playwright tests OK) |
| #18 case tool | `case-tool-red.txt`, `case-check-before.txt` | `case-tool-after.txt` (3 temp-repo tests OK), `case-check-after.txt` |
| #20 branches | `branches-before.txt` | `branch-review.md` |

## Gate 3 — Implementation + self-check with evidence

### 3.1 Implemented scope

| Audit | Change | Key files |
|---|---|---|
| #8 | Deleted tracked `tools/fixtures/bad_content.html`; test dynamically generates a temp fixture from the checker's own `FORBIDDEN` constants; regression asserts fixture absent. | `tools/test_check_site.py`, `tools/fixtures/bad_content.html` (deleted) |
| #9 | Published gate wins; CN/RU product titles/meta/og/hero/cross-cards/home/index/JSON-LD rewritten to gate-safe localized standards; decision doc records follow-up for external rule owner. | CN/RU product/home/index/answers pages, `docs/cleanup-20261231/terminology-decision.md` |
| #13 | Added text-safe `--brand-text: #006DA3`; used on links hover/kicker/primary button/step number; `.form-error: #A55212`; added `.copy-btn`/`.copy-status`; removed `low-contrast` exemption from `.impeccable/config.json`. | `assets/css/site.css`, `.impeccable/config.json` |
| #15 | Removed predicted approval dates in capabilities (EN/CN/RU), replaced with review-in-progress wording; no dates added. | `capabilities/index.html`, `cn/capabilities/index.html`, `ru/capabilities/index.html` |
| #16 | All 60 bare title-case `Dual Chamber` product-name uses replaced (`Pen Injector`, CN `双腔注射笔`, RU `Умная двухкамерная шприц-ручка` / eSimDuo wording); C09 hard assertion added; lowercase generic descriptions retained as plan allows. | EN/CN/RU nav/footer/cards/programs/FAQ/JSON-LD, `docs/geo/geo-checks.py` |
| #17 | No third-party form service. Kept mailto to `bd@summed-medtech.com` with localized prefilled subject/body; added explicit email display, copy-email and copy-inquiry buttons with fallback and `aria-live` status. | `assets/js/site.js`, `contact/`, `cn/contact/`, `ru/contact/`, `tools/test_contact_form.py` |
| #18 | Rewrote `tools/fix-case-collision.sh` to auto-discover case collisions from `git ls-files`, normalize disk dirs to lowercase, restore canonical files from index, flag variants skip-worktree, and validate in `--check`; added temp-repo regression tests. | `tools/fix-case-collision.sh`, `tools/test_fix_case_collision.py` |
| #20 | Reviewed 5 unmerged branches without merge/delete; documented rationale and ancestor checks. | `docs/cleanup-20261231/branch-review.md` |
| optional URS | Removed three-language chamber-volume/chamber phrasing from eSimDuo answer pages and FAQ JSON-LD; kept dose format + human factors + three-step story. | `answers/dual-chamber-pen-injector/`, `answers/pen-injector-oem-faq-12-questions/` + CN/RU twins |

### 3.2 Acceptance criteria — verbatim evidence

| # | Criterion | Evidence / command result | Status |
|---|---|---|---|
| 1 | Gate-all ALL PASS; links broken=0; diff check exit 0 | `gate-after.txt`: `ICP-CHECKS: ALL PASS (18 passed)`, `GEO-CHECKS: ALL PASS (30 passed)`, `REDIRECT-CHECKS: ALL PASS (14 passed)`, `GATE-ALL: ALL PASS`, `exit=0`; `python3 tools/check-links.py .` → `files=198 checked=3243 broken=0`; `git diff --check` exit 0 | PASS |
| 2 | Checker tests pass; fixture absent/untracked; new docs/tests no unannounced token | `test_check_site.py` → `Ran 5 tests ... OK`, exit 0; `fixture_exists=no`, `tracked_fixture_count=0`; `acceptance-after.txt`: at A/B scan, 36 new files scanned (34 added in `d74a3dc` + 2 evidence files), 0 hits; modified added-line hits 0. Gate 4 correction to the evidence wording: after `b765c9f`, the **exact** `FORBIDDEN[0]` literal remains only in unchanged `tools/check_site.py:19` and pre-existing unchanged `plans/2026-12-29-esimduo-term-and-runbook-oss.review.md:130`; `docs/geo/geo-checks.py` lines 7/321/342 are case-variant occurrences, not exact literal; `tools/test_check_site.py`'s baseline literal was removed by this task. No added line and no new file (including review file) contains the literal. | PASS |
| 3 | Exact title-case grep 0; C09 PASS; CN/RU blocked terms 0 | `grep -RIn --include='*.html' '\bDual Chamber\b' . --exclude-dir=.git --exclude-dir=tools` → 0 lines; `geo-checks.py` C09 → `[PASS]`; `grep -RInE --include='*.html' '多剂量|multi-dose|卡式瓶|cartridge' cn ru` → 0; approval terms `已注册|已批准|已上市` in CN/RU → 0. Case-insensitive grep still finds **8** lowercase generic descriptors (`dual chamber`, `Dual chamber`) in answers index/FAQ meta, paragraph, and heading/table cell; these are generic format wording, not the bare product name, and are explicitly permitted by the plan. | PASS |
| 4 | CN/RU product pages standard 3 elements; no new banned terms | GEO C09 PASS; `localized-terms-after.txt` captures standard descriptors on CN/RU product pages (e.g. eSyrpen CN `可重复使用电子智能笔式注射器`, RU `многоразовая электронная умная шприц-ручка`; Multtipen/Simject localized descriptors); gate-all page checks pass. | PASS |
| 5 | All text contrast combos ≥ 4.5:1; no low-contrast exemption; rendered scan 0 | `contrast-after.txt`: 10 used combos, min `#006DA3` on pale `4.96:1`, `ALL USED PALETTE COMBINATIONS >= 4.5:1`, `config low-contrast exemption present: False`; `.impeccable/config.json` `low-contrast` count 0; `contrast-rendered-after.txt` tail `DONE runs=114 fail=0`. | PASS |
| 6 | Capabilities dates grep 0 | `grep -nE 'Mar 2027|2027|estimated approval|approval expected' capabilities/index.html` → 0 lines; site-wide `dates-after.txt` count 0. | PASS |
| 7 | Contact pages explicit email + copy buttons; prefilled subject/body tests pass; no third-party form | `test_contact_form.py` → `Ran 6 tests ... OK`, exit 0 (`test_no_third_party_form_endpoint`, localized labels, email copy, inquiry copy, mailto subject/body); each of `contact/index.html`, `cn/contact/index.html`, `ru/contact/index.html` has `bd@summed-medtech.com`, `id="copy-email"`, `id="cf-copy"`. | PASS |
| 8 | Case check OK; skip count 3; lowercase dirs; temp-repo tests pass | `fix-case-collision.sh --check` → `CASE-COLLISION: OK (3 pairs clean)`, exit 0; `git ls-files -v \| grep -c '^S '` = 3; `ls -ld contact cn/contact ru/contact` all lowercase; `test_fix_case_collision.py` → 3 tests OK, exit 0 (`case-check-after.txt`, `acceptance-after.txt`). | PASS |
| 9 | Branch review covers 5 branches; no merges | `branch-review.md`: 5 branch refs (geo-week1, site-refresh-geo, uiux-evidence, fork/uiux-evidence, fork/agent/uiux-fix-pass) with tips/findings/actions; `git merge-base --is-ancestor origin/AlexCHONG8/geo-week1 HEAD` exit 0; `git log --merges --oneline main..HEAD` empty. | PASS |
| 10 | Staging contact/products/FAQ 200; deleted fixture 404; no production DNS change | `push-and-staging.txt`: 200 `/`, `/contact/`, `/products/`, `/answers/pen-injector-oem-faq-12-questions/`, `/cn/products/esimject/`, `/ru/products/esimject/`, `/cn/contact/`, `/ru/contact/`, CSS, JS; **404** `/tools/fixtures/bad_content.html`; no production DNS/ICP changes. | PASS |
| 11 | Independent review PASS at `plans/2026-12-31-cleanup-website.review.md`; final H SHA/push in `push-and-staging.txt` | Fresh non-fork reviewer (`cleanup-reviewer`) reviewed `b765c9f` and wrote PASS in `plans/2026-12-31-cleanup-website.review.md`; this signoff commit H includes the review file and the Gate 4 update. Final H SHA/push recorded in `docs/cleanup-20261231/push-and-staging.txt` by post-signoff evidence commit I. | PASS |

### 3.3 Red lines / boundaries

- **Unannounced token**: no literal in plan, selfcheck, new tests, evidence, review, or outgoing reports; always `FORBIDDEN[0]`. Exact historical literal remains only in unchanged `tools/check_site.py:19` and pre-existing unchanged `plans/2026-12-29-esimduo-term-and-runbook-oss.review.md:130` (gate tool and prior review document, not touched by this clean-up); `docs/geo/geo-checks.py` has case-variant occurrences only; deleted public fixture removes the staging exposure.
- **Gate not weakened**: `tools/check_site.py` FORBIDDEN list, ICP, GEO (expanded to 30 checks incl. C09), redirects all pass; no whitelist added.
- **No third-party form**: no external endpoint/action; explicit email preserved in all 3 languages.
- **No production cutover**: only GitHub Pages branch push; no DNS/ICP changes.
- **External terminology rule**: untouched; `terminology-decision.md` asks its owner to reconcile the Chinese multi-dose descriptor with the published gate.
- **Lowercase generic wording**: `dual chamber` remains as a descriptive technical phrase, not as the product name; raw title-case `Dual Chamber` is zero and enforced by C09.
- **No spec/date/patient claims added**; no customer/NDA/unpublished formula added.
- **AGENTS.md** at `/Users/alexm5/Summed/09_Website/AGENTS.md` remains untracked and uncommitted.

### 3.4 Commits / evidence

- Implementation + evidence **A** `d74a3dc`: 90 files changed, +2055/−258 (55 modified site/tool files, 1 deleted fixture, 34 new files: 1 plan + 31 cleanup evidence files + 2 test scripts).
- Evidence **B** `8f15d80`: 2 files, +117 (`case-check-after.txt`, `acceptance-after.txt`).
- Evidence **C** `4703add`: 1 file, +40 (`push-and-staging.txt`).
- Evidence **D** `b765c9f`: 1 file, +88 (`plans/2026-12-31-cleanup-website.selfcheck.md`), pushed before review so reviewer sees a clean tree; cumulative baseline `dc875f33..b765c9f`: **94 files changed, +2300/−258**.
- Signoff **H**: adds `plans/2026-12-31-cleanup-website.review.md` and this Gate 4 update to the selfcheck (after reviewer PASS); H SHA/push recorded in `push-and-staging.txt` via post-signoff evidence commit I.
- Evidence directory `docs/cleanup-20261231/` contains before/red/after/acceptance/push records listed in the plan; key files: `gate-after.txt`, `acceptance-after.txt`, `case-check-after.txt`, `push-and-staging.txt`, `terminology-decision.md`, `branch-review.md`.
- Staging: `https://alexchong8.github.io/summed-website/`; A/B push attempt 1 exit 0 at 2026-12-30T01:12:39Z, remote main `8f15d80`; C push attempt 1 exit 0, remote main `4703add`.

### 3.5 Open items handed off

1. **External terminology rule owner**: reconcile `~/Summed/00_Executive-Assistant/rules/product-terminology.md` Chinese multi-dose descriptor with the published site gate (decision recorded, rule file deliberately not edited).
2. **Old branches**: kept unmerged per `branch-review.md` (historical reference only).
3. **No production DNS/ICP cutover** in this task.

## Gate 4 — Independent review

- Reviewer: `cleanup-reviewer`, fresh non-fork subagent; reviewed HEAD `b765c9f8687471652c1f7c26d1067793504245fc`, range `dc875f33..b765c9f`.
- File written: **only** `plans/2026-12-31-cleanup-website.review.md`.
- Verdict: **PASS** — no blocking findings; all 11 acceptance criteria pass (criterion #11's H push record explicitly deferred to signoff I by design).
- Independent commands all passed: `test_check_site.py` 5/5; `docs/geo/geo-checks.py` 30 passed (C09 PASS); `check-links.py .` `files=198 checked=3243 broken=0`; `test_contact_form.py` 6/6; `test_fix_case_collision.py` 3/3; `fix-case-collision.sh --check` OK / skip-worktree 3; `git diff --check` exit 0; bare `\bDual Chamber\b` = 0; CN/RU blocked terms = 0; capabilities/site-wide `2027` = 0; `git log --merges main..HEAD` = 0; masked added-line scan 0/2300; staging `/`, `/contact/`, `/products/`, FAQ = 200 and deleted fixture = 404.
- Non-blocking observations accepted: (1) historical-literal wording tightened above (pre-existing unchanged files only, no new hit); (2) lowercase generic `dual chamber` remains as plan permits; (3) EN eSimDuo `<title>` title-case `Smart Dual-Chamber Pen Injector` kept — not the bare name, C09 passes; (4) external terminology rule owner reconciliation remains an explicit handoff.
- Limitations stated by reviewer: full `tools/gate-all.sh` (~7 min) and 114-run rendered contrast scan were not rerun; results taken from `gate-after.txt` and `contrast-rendered-after.txt`. No code change followed PASS, so those results remain current.
- No fixes required after review; no code/test files changed after `b765c9f`.
