# Round 2 records: what was checked, against which revision

Draft section for the 18 December 2026 write-up, from the maintainer's side. It states
what was checked, against which named revision, and what remains open. It claims no
conformance and no measurement of its own.

## What the record set is

A record states, for one implementation and one appendix case, the pins, the label
(`independently_run` or `author_operated`), the declared status, the decision and its
reason code in the implementation's own vocabulary, the evidence digest and the residual.
A **statement** is the same envelope for an observation that is not a case row: it carries
no case, start event or decision, and its `declared.status` is `not_measured` or
`not_applicable`.

The format is in `schema/case-record.schema.json`; `schema/validate_records.py` restates it
without dependencies, so a reader can check a record without installing anything.
`records/index.json` is the list a reader checks against: every record file appears once with
its SHA-256, and `scripts/check_index.py` fails on a digest mismatch or an unindexed file.
The index also names who checked each entry, because the maintainer does not check their own
implementation's records.

## Version history, and why each revision exists

| Revision | Change | Why |
|---|---|---|
| 0.2 | First version, after the reviews on #32 | The record requirements of #13 §7 needed a machine-checkable shape |
| 0.2.1 | Case 1/3/4 requirements conditioned on `declared.status` | A record that declares `not_measured` has no start event to cite; demanding one invites placeholder timestamps. Found by re-running the validator against the records as served |
| 0.3 | Statement form; `observation` block; case 3a | An outside observation is not a case row; the local mechanism notes (rule version actually enforced, last version independently confirmed, retained state) otherwise live only in residual prose; 3a was adopted in #22 |
| 0.3.1 | `evidence.sources`: additional sources, each with its own digest and claim | A claim resting on two artifacts (case 5a: the portability output and the test log) otherwise puts the second digest in unchecked prose; found in the 14 December review on #32 |

A validation result must name the revision it ran against. Two people can both be right and
disagree when one of them ran an uncommitted edit.

## Check results

Operator record set, Rev 6 as served (`MANIFEST.sha256` `d51735f4…`, 49 entries, 11 records
for MintID, Proofable and Radiolaria OS):

| Command | Schema revision | Result |
|---|---|---|
| `python3 schema/validate_records.py --dir records/` | `9f81222` (0.3) | 11/11 valid |
| the same | `f70a5f6` (0.2.1) | 11/11 valid |
| the same | `cf4ab1f` (0.2) | 8/11, the three failures all on the `start_event` requirement |
| `python3 scripts/check_index.py` | 0.3.1 | 2 entries, 2 record files, digests match |

All 11 record files match their `MANIFEST.sha256` digests. The three 0.2 failures are
`mintid-case-4`, `radiolaria_os-case-1` and `radiolaria_os-case-3`; 0.2.1 fixed the schema,
not the records, and no record changed.

The index has two entries: Prism ID's declared session lifetime (a statement written from outside the
implementations under test, `pending_author_confirmation` until its author regenerates it against the
statement form) and AL.Next's case 3a probe bundle (eleven component observations, `author_operated`,
confirmed by its author, envelope written by the maintainer at the author's request).

## Our own contribution, and its label

Radiolaria OS reference release `800f38c3407b3f4ec93dc943c977ffeecb614881`, replayed by the
operator on 2026-11-23; every result is `author_operated`. `mapping.md` states per appendix
case what the baseline supplies, what it does not, and the residual. There is no
Alakris-hosted service in the baseline, nothing was deployed during the window, and no
network, provider or real-world effect call occurred.

## Open

- **Named maintainer.** The role produced the results above; the chairs settle the name (the
  terms list it as open). #32.
- **Who checks the Radiolaria rows.** The maintainer does not check their own
  implementation's records. The Radiolaria replay and mapping are the maintainer's, so either
  another named participant re-checks those rows or the chairs do. #32.
- **0.3 and 0.3.1 adoption.** The group has not yet agreed the statement form, the `observation` block
  or `evidence.sources`; they are published and in use for the index, not ratified by the round.
- **Case 5a correction.** The Rev 6 record cites only the portability output; the test log with
  `consumed_key_permanently_closed` is a second source (SHA-256 `5924a9b2…`). A correction note or new
  revision binding both sources is the right path; Rev 6 stays byte-identical. The operator's matrix CSV
  still differs on `in_flight_effect` and should be reconciled in the same correction.
- **What the records cannot show.** A comparison end to end. Records state what each
  implementation declared, under which pins, with which residual; they are not independent
  measurements and they do not certify conformance.
- **Probe logs.** An implementation may have raw probe output that is not a case record
  (for example, the eleven AL.Next component probes on #22). It needs the envelope fields
  before it can be indexed; that is a shape task, not a judgement of the results.
