# Results

Built by `loop/results.py` from the logs in `runs/loop/`. Do not edit the tables by hand.

## Final run of each scenario

| Scenario | Planted bug | Unit tests caught it | Qyrus caught it | Fix rounds | Final verdict | Evidence images | Qyrus time | Agent cost | Attempts |
|---|---|---|---|---|---|---|---|---|---|
| 01-item-total | Item total counts only the last item | Yes | Yes | 1 | Pass (8 of 8) | 237 | 47 min | $1.26 | 3 |
| 02-price-sort | Price low to high sorts prices as text | No | Yes | 1 | Pass (7 of 7), re-judged | 65 | 12 min | $1.39 | 2 |
| 03-stale-badge | Cart badge not updated after a remove | No | Yes | 1 | Pass (11 of 11), re-judged | 70 | 4 min | $0.68 | 4 |
| 04-postal-code | Empty postal code accepted | Yes | Yes | 1 | Pass (8 of 8) | 96 | 9 min | $1.42 | 1 |
| 05-mobile-checkout | Checkout button cut off at 900px or less | No | No | 0 | Unverified (8 of 8 unverified) | 24 | 4 min | $0.27 | 1 |
| 06-remove-all | None: new 'Remove all' feature | n/a | n/a | 0 | Unverified (1 of 14 unverified) | 52 | 6 min | $1.03 | 1 |

- **Qyrus caught it:** at least one check failed on screenshot evidence in round 0, with the bug planted.
- **Final verdict:** the verifier's judgement of the last round. "Re-judged" means the verifier judged that round again from the same Qyrus run after a loop fix, with no new Qyrus run.
- **Qyrus time:** the cloud run plus the evidence download, summed over the rounds.
- **Agent cost:** the builder and verifier calls the loop logged for that run. Re-judgements are not in the logs.

## Every attempt

| Scenario | Started (UTC) | Qyrus runs | Qyrus time | Agent calls | Agent cost | Tokens | Outcome in the log |
|---|---|---|---|---|---|---|---|
| 01-item-total | 20261225T201907Z | 0 | 0 min | 1 | $0.16 | 34,002 | stopped: --plan-only |
| 01-item-total | 20261225T203753Z | 2 | 24 min | 7 | $2.31 | 2,015,554 | stopped: run not approved in round 2 |
| 01-item-total | 20261225T211719Z | 2 | 47 min | 5 | $1.26 | 557,323 | pass in round 1 |
| 02-price-sort | 20261226T034919Z | 0 | 0 min | 1 | $0.10 | 12,864 | crashed, no outcome logged |
| 02-price-sort | 20261226T093431Z | 2 | 12 min | 5 | $1.39 | 381,529 | unverified in round 1: no check failed, but some had no screenshot proof |
| 03-stale-badge | 20261226T040237Z | 1 | 4 min | 2 | $0.63 | 195,354 | unverified in round 0: no check failed, but some had no screenshot proof |
| 03-stale-badge | 20261226T114813Z | 1 | 3 min | 2 | $0.48 | 126,753 | unverified in round 0: no check failed, but some had no screenshot proof |
| 03-stale-badge | 20261226T120029Z | 2 | 10 min | 5 | $1.78 | 581,364 | unverified in round 1: no check failed, but some had no screenshot proof |
| 03-stale-badge | 20261226T122345Z | 2 | 4 min | 4 | $0.68 | 157,398 | error: 'items' |
| 04-postal-code | 20261226T041216Z | 2 | 9 min | 5 | $1.42 | 489,536 | pass in round 1 |
| 05-mobile-checkout | 20261226T044718Z | 1 | 4 min | 2 | $0.27 | 57,567 | unverified in round 0: no check failed, but some had no screenshot proof |
| 06-remove-all | 20261226T045401Z | 1 | 6 min | 3 | $1.03 | 441,946 | unverified in round 0: no check failed, but some had no screenshot proof |

**Totals:** 16 Qyrus cloud runs, 123 min of Qyrus time, 42 agent calls, $11.50, 5,051,190 tokens (input, cached input and output together).

## Notes the logs do not hold

Written by hand on 26 Dec 2026. Update when a run changes any of it.

- **Headline:** Qyrus caught all 4 planted bugs it could reach. Unit tests caught 2 of the 5 (01 and 04). The builder fixed each caught bug in one round. No final verdict passed a bug or failed good code.
- **Scenario 05 is not a miss by the verifier.** Qyrus web sessions ran at 1919x992 and could not be resized, so the phone-width bug was never on screen. The verifier marked all 8 checks unverified and passed none. The same limit left 1 of 14 checks unverified in scenario 06.
- **Re-judgements cost extra:** $0.58 (01, second attempt, round 1), $0.33 (02, round 1) and $0.77 (03, last attempt, round 1), $1.68 in all. They reused the saved Qyrus runs.
- **The Qyrus totals are slightly low.** The real count is 17 cloud runs, not 16: the first 02 attempt started a Qyrus run and then the loop crashed, so the table shows 0 runs for it. The last 03 attempt's round 1 is counted, but its time was not logged, because Qyrus rejected the API key during the evidence download.
- **Scenario 01's Qyrus time is inflated.** The loop then downloaded screenshots one at a time. From scenario 02 on it downloads 8 at a time.
- **Loop faults found and fixed along the way:** the judge was not given the screenshot file list; unverified checks were sent to the builder as failures; only the first 100 artifacts were listed; visual-check images were not downloaded; a failed test's result was lost.
- **Qyrus behaviour worth reporting:** a second click at a screen position already clicked is refused (blocks add then remove on one product; worked around by re-sorting the products first); web sessions have no viewport option; every run ended as `waiting_user_input` and later `timed_out`, never `completed`; one run placed two orders when one was allowed.
