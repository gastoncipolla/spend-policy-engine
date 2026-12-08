# Changelog

What changed in Covered, newest first. The challenge was submitted on 2026-11-20 at commit
`ccb87a0`, tagged [`challenge-submission`](https://github.com/gastoncipolla/spend-policy-engine/tree/challenge-submission).
Everything under "After submission" came later.

## After submission

### Fixed
- After submitting an expense the form is cleared, so pressing *Submit* again no longer files
  the same expense twice (#18).
- The activation error names rules and clauses as on the finance page (`R17, R18`, `U3`)
  instead of raw id lists (#18).
- `/finance` with nobody signed in redirects to the demo panel, like the other pages. A
  finance form sent after the sign-in is lost keeps its "choose a user" message (#18).
- The user menu closes on an outside click or Escape, and focus returns to it (#18).

### Changed
- One `clause_in_text` helper (`covered.compiler.text`) instead of a copy in the policy
  services (#18).
- Removed the unused `unconfigured_compiler` and `COMPANY_CURRENCY` (#PR).
- One `WEEKDAY_NAMES` constant for rule messages and rule descriptions (#PR).
- The compiler and intake providers share their call metadata, error class and
  `COVERED_PROVIDER` switch (`covered.llm`) (#PR).
- One formatter for validation errors in the API, CLI and compiler; a problem with no field is
  shown as its message alone (#PR).

## Challenge submission (2026-11-20)

The deliverable: deterministic rules engine with five rule types, policy compiler (LLM proposes,
code validates, finance approves), Ask Covered intake, roles and permissions, JSON API, CLI and
pages, compiler and intake evals, CI. See the [write-up](docs/WRITEUP.md) and the
[video](https://www.loom.com/share/88e2f936963d4fdc902d2d5c475a594b).
