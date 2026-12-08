# Data model

The tables behind Covered, how they relate, and which relationships the database enforces.
The source of truth is the SQL in [`store/migrations/`](../src/covered/store/migrations/);
the logical model and its rules are in [SPEC §2](SPEC.md#2-domain-model). A test
([`test_data_model_doc.py`](../tests/test_data_model_doc.py)) checks the foreign keys listed here
against a freshly migrated database, so this page cannot drift from the schema.

## Diagram

Solid lines are foreign keys. Dashed lines are relationships the code relies on but the database
does not enforce (see [Relationships without a foreign key](#relationships-without-a-foreign-key)).

```mermaid
erDiagram
    policies ||--o{ policy_versions : "has versions"
    policy_versions ||--o{ rules : "compiles to"
    policy_versions ||--o{ uncompilable : "flags"
    policies |o--o{ employees : "assigned to"
    employees |o--o{ employees : "manages"
    employees ||--o{ employee_roles : "has"
    roles ||--o{ employee_roles : "granted as"
    employees ||--o{ expenses : "submits"
    expenses ||--o| decisions : "decided by"
    policy_versions ||..o{ decisions : "evaluated with (no FK)"
    employees ||..o{ decisions : "for (no FK)"
    employees ||..o{ idempotency_records : "sent by (no FK)"

    policies {
        int id PK
        text name
    }
    policy_versions {
        int policy_id PK, FK
        int version PK
        text text
        text status "draft, compiling, compile_failed, active, retired"
        text compile_error
        json compile_meta
        text compiling_since "compile lock lease"
        text created_by "audit"
        text created_at
        text activated_by "audit"
        text activated_at
    }
    rules {
        int id PK
        int policy_id FK
        int version FK
        text type
        json params
        text clause "literal quote of the policy text"
        text status "proposed, approved, rejected"
        text origin "llm, manual"
        json flags
        text reviewed_by "audit"
        text reviewed_at
    }
    uncompilable {
        int id PK
        int policy_id FK
        int version FK
        text clause
        text reason
        json categories
        text effect "requires_review, informational"
        text status "proposed, confirmed"
        text classified_by "audit"
        text classified_at
    }
    employees {
        text id PK
        text name
        int policy_id FK
        text manager_id FK
        text token UK "demo only"
    }
    roles {
        text code PK
        text description
    }
    employee_roles {
        text employee_id PK, FK
        text role PK, FK
    }
    expenses {
        int id PK
        text employee_id FK
        int amount_minor "minor units, > 0"
        text currency
        text category
        text merchant
        text occurred_at "as entered, with offset"
        text occurred_at_utc "for period windows"
        text justification
        text pre_approval_id
        text status "approved, pending, rejected"
        text created_at
        text resolved_by "audit"
        text resolved_at
    }
    decisions {
        int id PK
        int expense_id FK, UK
        text employee_id
        int policy_id
        int policy_version
        text outcome
        json reasons
        json warnings
        text evaluated_at
    }
    idempotency_records {
        text actor_id PK
        text key PK
        text request_hash
        int status_code
        json response
        text created_at
    }
```

`json` columns are `TEXT` in SQLite holding a validated Pydantic dump. Timestamps are ISO 8601
text. `schema_migrations` (applied migration names) is left out of the diagram.

## Tables

| Table | Key | What a row is |
|---|---|---|
| `policies` | `id` | A named policy, e.g. "Travel and expenses". |
| `policy_versions` | `(policy_id, version)` | One text of a policy. At most one `active` per policy (partial unique index `one_active_version`); `active` and `retired` are immutable. |
| `rules` | `id` | A rule proposed by the compiler or added by finance, for one version. |
| `uncompilable` | `id` | A clause the compiler could not express, classified by finance. |
| `employees` | `id` | A user. `policy_id` is the policy that applies to them; `manager_id` their manager. |
| `roles` | `code` | Closed catalog: `employee`, `manager`, `finance`. Reference data loaded by a migration. |
| `employee_roles` | `(employee_id, role)` | One role of one user. A user can have several. |
| `expenses` | `id` | A submitted expense. Checks are not stored. |
| `decisions` | `id`, unique `expense_id` | The engine's decision for one submitted expense, with the policy version that produced it. |
| `idempotency_records` | `(actor_id, key)` | The stored response for an `Idempotency-Key`, scoped per user. |

## Foreign keys

Enforced on every connection (`PRAGMA foreign_keys = ON`). The test reads this table.

| Child | Columns | Parent | Columns |
|---|---|---|---|
| policy_versions | policy_id | policies | id |
| rules | policy_id, version | policy_versions | policy_id, version |
| uncompilable | policy_id, version | policy_versions | policy_id, version |
| employees | policy_id | policies | id |
| employees | manager_id | employees | id |
| employee_roles | employee_id | employees | id |
| employee_roles | role | roles | code |
| expenses | employee_id | employees | id |
| decisions | expense_id | expenses | id |

## Other constraints

- `CHECK` on every status column, on `rules.origin`, `uncompilable.effect`,
  `policy_versions.version >= 1` and `expenses.amount_minor > 0`.
- Partial unique indexes: one active version per policy; one user per demo `token`.
- Triggers on `employees` and `employee_roles`: a `manager_id` must point to a user with the
  `manager` role, and that role cannot be removed while someone reports to them.
- Index `expenses_by_period (employee_id, category, occurred_at_utc)` serves the period totals
  of `period_limit` rules.

## Relationships without a foreign key

Some are on purpose, some are gaps.

**On purpose**
- **Audit columns** (`created_by`, `activated_by`, `reviewed_by`, `classified_by`,
  `resolved_by`) and `idempotency_records.actor_id` hold a user id with no foreign key, so the
  audit trail never depends on the user row still existing.
- **`decisions.reasons`** is JSON; each reason names a `rule_id` or `uncompilable_id`. The
  decision is a snapshot: it keeps the clause and message as they were when it was made.
- **Categories and rule types** are closed catalogs in code (`Category`, the rule type union)
  validated by Pydantic before any write, not tables.

**Gaps** (the services keep them consistent; the database does not check them)
- `decisions.employee_id` → `employees.id`.
- `decisions (policy_id, policy_version)` → `policy_versions (policy_id, version)`.
- `expenses.category` and `rules.type` have no `CHECK` against their catalogs.

A migration that adds the two `decisions` foreign keys is the next step: SQLite needs the same
table rebuild as [`004`](../src/covered/store/migrations/004_data_model_integrity.sql).

## On Postgres

The model is already relational; the move is a translation, contained in `store/`:

- `INTEGER PRIMARY KEY AUTOINCREMENT` → `bigint GENERATED ALWAYS AS IDENTITY`; text timestamps →
  `timestamptz`; JSON text → `jsonb`; status `CHECK`s → `CHECK` or enum types.
- Categories and rule types could become reference tables with foreign keys, like `roles`.
- The triggers become PL/pgSQL triggers, or the manager rule stays in the services only.
- Period limits under concurrency: a running-total row per `(employee_id, category, period)`
  locked with `SELECT ... FOR UPDATE` instead of SQLite's single writer (see
  [ARCHITECTURE](ARCHITECTURE.md)).
