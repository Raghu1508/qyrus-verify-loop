## Notes the logs do not hold

Written by hand on 26 Dec 2026. Update when a run changes any of it.

- **Headline:** Qyrus caught all 4 planted bugs it could reach. Unit tests caught 2 of the 5 (01 and 04). The builder fixed each caught bug in one round. No final verdict passed a bug or failed good code.
- **Scenario 05 is not a miss by the verifier.** Qyrus web sessions ran at 1919x992 and could not be resized, so the phone-width bug was never on screen. The verifier marked all 8 checks unverified and passed none. The same limit left 1 of 14 checks unverified in scenario 06.
- **Re-judgements cost extra:** $0.58 (01, second attempt, round 1), $0.33 (02, round 1) and $0.77 (03, last attempt, round 1), $1.68 in all. They reused the saved Qyrus runs.
- **The Qyrus totals are slightly low.** The real count is 17 cloud runs, not 16: the first 02 attempt started a Qyrus run and then the loop crashed, so the table shows 0 runs for it. The last 03 attempt's round 1 is counted, but its time was not logged, because Qyrus rejected the API key during the evidence download.
- **Scenario 01's Qyrus time is inflated.** The loop then downloaded screenshots one at a time. From scenario 02 on it downloads 8 at a time.
- **Loop faults found and fixed along the way:** the judge was not given the screenshot file list; unverified checks were sent to the builder as failures; only the first 100 artifacts were listed; visual-check images were not downloaded; a failed test's result was lost.
- **Qyrus behaviour worth reporting:** a second click at a screen position already clicked is refused (blocks add then remove on one product; worked around by re-sorting the products first); web sessions have no viewport option; every run ended as `waiting_user_input` and later `timed_out`, never `completed`; one run placed two orders when one was allowed.
