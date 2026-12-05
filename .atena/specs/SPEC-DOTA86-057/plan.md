---
id: PLAN-DOTA86-057
spec_id: SPEC-DOTA86-057
status: active
approval:
  mode: per-plan
---

# Plan of flight — SPEC-DOTA86-057

## Plan mode

- Origin: `planned`
- Reconstruction: `false`

## Recommended approach

Extend the existing Playtester account tools behind the current authorization gate. Implement reset and balance adjustments as dedicated server operations with transactions, bounds checks, self-only targeting and distinct audit events. Use a progress generation so historical Ledger rows remain auditable but no longer count toward a fresh test run. Do not reset federation identity, Playtester entitlement, external entitlements, shared data or central wallet state.

## Reuse

### S-004 UI clarification

At the user's request, replace the free-form balance delta with separate quick-action groups for Pontos and Fragmentos: `+50`, `+100`, `+500`, `-50`, `-100`, and `-500`. A reason remains required; clicking a valid button applies immediately. This keeps the same account-only adjustment API, guardrails and audit trail within the approved S-003 scope.

- Existing `/api/playtest/tools` permission check and `playtest.check` behavior.
- `sandbox.reset_day`, `sandbox.set_stage`, and the `playtest_*` Ledger convention.
- Existing `PlaytestTools` tab, confirmation dialog, notification and account refresh patterns.
- Current Player/card/deck/progression models and test patterns.

## Implementation sequence

1. `S-001` — Inventory account creation/defaults, Player fields, Ledger consumers and owned/shared relations; finalize reset matrix and balance bounds against current code. **Complete.**
2. `S-002` — Implement atomic, self-only reset and point/fragment adjustment APIs with authorization, validation, idempotency, progress generations and dedicated Ledger details.
3. `S-003` — Add the Playtester UI, explicit reset confirmation, balance preview/feedback and clear descriptions of retained state.
4. `S-004` — Verify API security/economy invariants, reset equivalence, idempotency, regression behavior, responsive UI; record evidence and reconcile state.

## Approval checkpoints

Mode: `per-plan`, selected by the user on 2026-12-04. The complete scope and four implementation steps are authorized by the PLAN checkpoint.

```yaml
mode: per-plan
checkpoints:
  - id: PLAN
    status: approved
    approved_at: "2026-12-04"
    approved_by: user
    scope_revision: 1
```

## Expected changes

- API, models only if necessary for a dedicated audit model, tests, Playtester account tools UI, and new evidence.
- No canonical records, central wallet, account identity, permissions, shared records, publishing or deployment.

## Validation

- Focused API tests: authorization, own-account boundary, reset/default equivalence, preserved identity/entitlement/audit, atomicity, invalid/negative/overflow/oversized deltas, duplicate operation handling, Ledger segregation and non-playtester regression.
- Existing Playtester API suite and the project's web build/UI checks at narrow and wide sizes.
- Review audit and metrics consumers for the new event types.

## Limits

- No dependency additions.
- Changes limited to the files/systems named in the spec unless a concrete conflict is presented for approval.
- No remote calls, data resets on shared environments, publication or deployment.

## Recovery

Revert application code and UI changes. If a migration is needed, provide a tested reversible migration. Do not attempt to reverse individual account reset/adjustment events by deleting audit history; restore an affected local test account from its recorded pre-operation snapshot or create a fresh dev account.

## Mandatory gates

- Separate explicit authorization before running destructive reset against any shared/staging/production account, changing permissions, touching central-wallet state, or deploying/publishing.
- Approval of the chosen plan mode and checkpoint before implementation.

## Approval record

```yaml
mode: per-plan
checkpoints:
  - id: PLAN
    status: approved
    approved_at: "2026-12-04"
    approved_by: user
    scope_revision: 1
```

## Step progress and prepared handoff

Revision: 1. Active after the user's per-plan approval. Current step: S-004; 3 complete, S-004 remains open.

| Step | Objective | Inputs | Deliverable | Actions/checks | Checkpoint/status |
| --- | --- | --- | --- | --- | --- |
| S-001 | Confirm reset matrix and bounds | Account creation, Player/relations, Ledger consumers | Reset matrix and bounds in evidence | Read-only inventory and acceptance review | PLAN approved; complete |
| S-002 | Add secure server operations | S-001 matrix, current playtest gate/Ledger | API behavior and audit events | Focused tests: 4 passed; broader suite has 1 fixture error recorded in evidence | PLAN approved; complete |
| S-003 | Add account tool controls | S-002 API contract | Playtester reset and balance UI | Production build and sandbox UI script passed; UI refined to six quick actions per resource at the user's request | PLAN approved; complete |
| S-004 | Close verification | API/UI implementation | Evidence and reconciled spec | Focused API checks, build, sandbox script and migration checks pass; combined legacy suite has one fixture error; authenticated browser check remains pending due local API connection refusals/restarts | PLAN approved; current |
