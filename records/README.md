# Submitting a Round 2 record

This directory is a **proposal** for how records could be collected, made in
`aaif/wg-identity-and-trust#32`. It becomes binding only if the group adopts it.

## Shape

One file per implementation per case, or one statement file that is not a case row:

```
records/<implementation-slug>/case-<case>.json
records/<implementation-slug>/statement-<slug>.json
```

The file must validate against `schema/case-record.schema.json` and pass
`schema/validate_records.py`. `scripts/check.sh` runs both, plus
`scripts/check_index.py`.

## Index

`records/index.json` is the list a reader checks against. Every record file must
appear in it exactly once, with its SHA-256 as stored. A record that is not in the
index is invisible; an entry whose file changed digest is worse than invisible.
`scripts/check_index.py` fails on both.

Each entry names who checked it. An entry in `pending_author_confirmation` is a
record the maintainer converted or accepted provisionally and the author has not
yet confirmed; the entry says so rather than presenting it as settled.

## What a record must state

- **Pins.** Implementation name, release (a tag, or `hosted` when the service runs the revision
  directly), and the exact revision (40-character commit). A hosted service that cannot name a commit
  says so in `served_revision` and is labelled accordingly.
- **Label.** `independently_run` or `author_operated`. A run by the implementation's own operator is
  never labelled independent.
- **Case.** One of `1, 2, 3, 3a, 4, 5, 5a, 5b, 6, 7, 8` from the #22 appendix. `3a` (status rollback
  after a newer status was accepted) was adopted there on 8 December 2026.
- **Start event** for cases 1, 3, 3a and 4 **when `declared.status` is `measured`**: what started the
  clock, when, and where that time comes from. A `not_measured` record cites no start event — a record
  that says it did not measure must not invent a timestamp to satisfy the schema.
- **Decision.** Outcome and reason code. The reason code is the implementation's own, **verbatim in its
  own case** (`DELEGATION_PROOF_DENIED` and `state_unproven` are both fine): a reader matches it against
  that implementation's published vocabulary, so the format does not normalise it.
- **Status fields, cases 3 and 3a.** `status_observed` says whether the decision rested on a status read.
  When it did, `status_version` (a counter, an epoch and height, or an opaque identifier) and
  `status_age_s` are required, with the `declared_bound_s`. When it did not, `status_age_s` is absent
  and `status_source` says the fields came from nowhere. `status_source` otherwise names the source:
  the decision's own record, or the implementation's public status read by the operator at the time.
- **Observation block, required for case 3a.** The local mechanism notes that would otherwise live only
  in residual prose: `mechanism`, and where they are known `effective_rule_version`,
  `last_confirmed_version`, `status_namespace` and `retained_state` (`present`, `missing`, `offline`,
  `untrusted`). The two version fields are recorded apart on purpose: the rule a decision actually
  enforced and the last version an independent party confirmed are not the same fact, and a rollback
  probe turns on the difference.
- **In-flight policy and outcome** where an action was in flight, with a target-side observation or an
  explicit `unknown`.
- **Evidence.** `record_sha256` digests what the record points at; `scope` says whether that is the
  published bundle or a private record that stays with the implementation. When a claim rests on a
  second source, add it to `evidence.sources` with its own `sha256` and a one-sentence `claim` — a
  second digest in prose is not checked by the validator (0.3.1). `verify` is optional and
  names a signature scheme, key or offline command, so a signed decision can be checked for origin.
- **Residual.** What the design knowingly leaves uncovered; required and non-empty.

## Statement records

A statement (`"kind": "statement"`) is a pinned observation that is **not** a case row: it carries the
pins, `declared.status` (`not_measured` or `not_applicable`), the evidence digest and the residual, and
it carries no `case`, `start_event`, `decision`, `in_flight` or `limit`. It exists because an outside
observation worth recording does not always claim a case from the appendix, and forcing it into a case
shape invites a field that says nothing true. The first entry in the index is such a statement: Prism ID's
declared session lifetime, written from outside the implementations under test.

## Review

- The maintainer checks shape, completeness, the reason-code rule and the residual rule. The maintainer
  does not judge whether an implementation conforms.
- The maintainer does not check their own implementation's records; a different named participant does,
  or the chairs do, and the index entry states who checked it.
- Disagreement about a check goes to the chairs, not to the maintainer.
