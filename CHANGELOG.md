# Changelog

What changed in Covered, newest first. The challenge was submitted on 2026-11-20 at commit
`ccb87a0`, tagged [`challenge-submission`](https://github.com/gastoncipolla/spend-policy-engine/tree/challenge-submission).
Everything under "After submission" came later.

## After submission

### Added
- [`docs/DATA-MODEL.md`](docs/DATA-MODEL.md): an ER diagram with the tables, keys and
  relationships, the constraints, which relationships have no foreign key (on purpose or as a
  gap) and the move to Postgres. A test checks its foreign keys against the migrated schema (#22).

### Fixed
- After submitting an expense the form is cleared, so pressing *Submit* again no longer files
  the same expense twice (#18).
- The activation error names rules and clauses as on the finance page (`R17, R18`, `U3`)
  instead of raw id lists (#18).
- `/finance` with nobody signed in redirects to the demo panel, like the other pages. A
  finance form sent after the sign-in is lost keeps its "choose a user" message (#18).
- The user menu closes on an outside click or Escape, and focus returns to it (#18).
- Amounts with more decimals than the 28-digit precision (`80.0000000000000000000000000000001`)
  and exponent notation (`1e2`) are rejected instead of being rounded or accepted (#19).
- Activation is blocked when two approved rules contradict each other, also when one is
  manual or was edited after compiling (`approved rules conflict: R3, R9`) (#19).
- An empty `COVERED_MODEL` uses the default model instead of sending model `""` to the API (#19).
- Ask Covered says "the current time was used" when a "today" expense before noon gets the
  current time, instead of saying noon was used (#19).

### Changed
- One `clause_in_text` helper instead of a copy in the policy services; it and the rule
  conflict check live in `covered.domain`, so the services do not import the compiler (#18, #19).
- Removed the unused `unconfigured_compiler` and `COMPANY_CURRENCY` (#20).
- One `WEEKDAY_NAMES` constant for rule messages and rule descriptions (#20).
- The compiler and intake providers share their call metadata, error class and
  `COVERED_PROVIDER` switch (`covered.llm`) (#20).
- One formatter for validation errors in the API, CLI and compiler; a problem with no field is
  shown as its message alone (#20).
- Code links in `docs/ARCHITECTURE.md` point at the current lines again, and a test keeps them
  from going stale (#21).

## Challenge submission (2026-11-20)

The deliverable: deterministic rules engine with five rule types, policy compiler (LLM proposes,
code validates, finance approves), Ask Covered intake, roles and permissions, JSON API, CLI and
pages, compiler and intake evals, CI. See the [write-up](docs/WRITEUP.md) and the
[video](https://www.loom.com/share/88e2f936963d4fdc902d2d5c475a594b).
