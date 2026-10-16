# Design decisions

## Separation of responsibilities

SusuService owns group state and rules. The CLI only collects input and formats
results. Immutable dataclass records represent payouts and report snapshots;
callers cannot accidentally change balances through a returned report. Internal
state is private by convention. There is one service instance per group, with no
module-global group state.

## Membership and payout order

Members retain insertion order. Blank IDs and duplicates are rejected; outer
whitespace is trimmed on registration and CLI payment lookup. IDs are otherwise
case-sensitive, so Ama and ama are distinct. Membership locks only after a valid
payment, preventing pot-size and rotation changes after contributions begin.
Unknown-member and rejected-payment operations never lock membership. An empty
group cannot accept payments or close a week.

For week w the recipient index is (w - 1) modulo member count. Rotation repeats
after the final member, including the one-member case. No cycle-end configuration
is provided.

## Exact money

Inputs are strings or Decimal objects; floats and other types are rejected by the
core API. Decimal avoids binary floating-point rounding, such as 0.1 + 0.2.
Strings use ordinary unsigned decimal notation with at most two fractional digits;
scientific notation, separators, whitespace and currency symbols are rejected.
Non-finite, non-positive, excessive-precision and over-limit amounts are rejected.
Accepted amounts are normalized to two decimal places. Decimal inputs retain the
same precision restriction, including trailing fractional zeros beyond two places.
A per-input cap of GHS 999999999999.99 keeps calculations comfortably inside the
standard Decimal precision for practical in-memory group sizes. The service assumes
the normal Python Decimal context; modifying its precision externally is unsupported.

## Payments and closure

Payments accumulate only in the current week and cannot exceed the amount owed.
All balances are calculated before closure mutates any state. An incomplete close
raises IncompleteWeek carrying every debtor and exact balance, leaving contributions,
week and history unchanged. A complete close records the pot, advances the week and
creates an empty current payment ledger. Calling close again immediately fails
because the new week is unpaid, preventing a duplicate payout. Earlier ledgers and
payout records have no edit API. Reports show every member's paid amount, balance,
status, next recipient and chronological payout history.

This atomicity is a single-process business-rule guarantee, not a database
transaction or crash-recovery guarantee. There are no threads, persistence or
external payment operations.

## Storage and errors

State lives in memory as required for this assignment. Restarting discards the group,
contributions and history. Domain validation raises SusuError (a ValueError subclass),
which the CLI displays without terminating the menu. EOF and Ctrl+C exit gracefully.
No exceptions are silently converted into successful operations.

## Validation and future work

The unittest suite covers the supplied worked example, validation, exact partial
payments, overpayments, failed-close atomicity, membership locking, empty groups,
rotation, history, report snapshots and the actual CLI subprocess.

With more time: SQLite persistence and transactions; a durable audit trail;
explicit member identity normalization; exportable reports; configurable cycle end;
interruption recovery and idempotency keys; concurrency controls. These are future
improvements, not implemented features.
