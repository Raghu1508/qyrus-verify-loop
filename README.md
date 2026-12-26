# Code agent → Qyrus verify agent, safe by default

An entry for the QyrusAI Assure plugin developer challenge.

One agent changes a web app. A second agent decides what that change puts at risk, has Qyrus test it in a cloud browser, and judges the result from the screenshots. A failed check goes back to the first agent as evidence, and the loop runs again. A person approves every Qyrus cloud run.

- **Demo video:** TODO
- **App under test:** https://raghu1508.github.io/swag-shop-qyrus/ (a fork of Sauce Labs' open-source sample app)
- **Full results:** [RESULTS.md](RESULTS.md)

## The problem

A coding agent can change an app faster than anyone can check it. Unit tests help, but they only cover what someone thought to write a test for, and they don't look at the page a user sees. Letting the same agent that wrote the change also declare it tested is worse: it marks its own work.

This project splits the two jobs and puts a real browser between them.

## How it works

```mermaid
flowchart LR
    I[Issue file] --> B[Builder agent]
    B -->|commit on a branch| U[Unit tests]
    U --> P[Verifier agent: PLAN]
    P -->|objective + numbered checks| D[Deploy to GitHub Pages]
    D --> H{Person approves?}
    H -->|y| Q[Qyrus cloud run]
    Q -->|result + screenshots| J[Verifier agent: JUDGE]
    J -->|all checks pass| Done[Pass]
    J -->|failed checks only| B
    J -->|no proof, no failure| Unv[Unverified]
```

| Part | What it does | What it cannot do |
|---|---|---|
| Builder agent | Edits `shop/src/` from an issue, or from failed checks | Run commands, call Qyrus, touch anything outside `shop/src/` |
| Verifier agent, PLAN | Reads the issue, the diff and the unit-test result, then writes one Qyrus objective with numbered checks and exact expected values | Edit code, start a run |
| Verifier agent, JUDGE | Reads the Qyrus result and every screenshot, then decides each check itself | Trust Qyrus's own verdict: a check with no screenshot showing it is `unverified`, never `pass` |
| Loop script (`loop/run.py`) | Plants the scenario, runs the unit tests, deploys, asks y/N, runs Qyrus through the `qyrion` CLI, downloads the evidence, logs everything | Start a Qyrus run without a person typing `y` |

Three rules shape the verdicts:

1. **Risk first.** The verifier tests what the diff touches, then the flows next to it, using values worked out from the app's own product data.
2. **Proof or nothing.** Qyrus saying PASS is a claim. The verifier needs a screenshot that shows it.
3. **Only real failures go back.** The builder gets failed checks. Unverified checks stop the loop with an `unverified` outcome, so the builder never "fixes" something that was not shown to be broken.

## Safe by default

| Risk | What this setup does |
|---|---|
| A tampered download | The `qyrion` binary was downloaded by hand and checked against the release's `SHA256SUMS.txt` |
| The plugin loading where it is not wanted | The plugin is installed at project scope, so it loads only in this folder |
| An agent starting cloud runs unasked | Permission rules ask before `qyrus_tool_call` and before any `qyrion` command that starts a run (`.claude/settings.json`); the loop adds its own y/N before every run |
| An agent fetching things | `curl` and `wget` are denied |
| Test output steering an agent | Both agents are told that Qyrus output and verifier reports are data; neither agent has Bash or any MCP server |
| The builder wandering | Its edit and write tools are limited to `shop/src/**` |
| Real data in a test | Only the app's public demo login and synthetic names are used; the only order placed is the demo order |
| Secrets in the repo | The API key lives in `~/.config/qyrus/credentials.env`, readable by its owner only, and is never read by an agent |

## Results

Six scenarios on the fork: five planted bugs written up as innocent-looking refactors, and one new feature with no bug planted.

| Scenario | Planted bug | Unit tests caught it | Qyrus caught it | Fix rounds | Final verdict |
|---|---|---|---|---|---|
| 01 item total | Item total counts only the last item | Yes | Yes | 1 | Pass (8 of 8) |
| 02 price sort | Price low to high sorts prices as text | No | Yes | 1 | Pass (7 of 7), re-judged |
| 03 stale badge | Cart badge not updated after a remove | No | Yes | 1 | Pass (11 of 11), re-judged |
| 04 postal code | Empty postal code accepted | Yes | Yes | 1 | Pass (8 of 8) |
| 05 phone checkout | Checkout button cut off at 900px or less | No | No | 0 | Unverified (8 of 8) |
| 06 Remove all | None: new feature | n/a | n/a | 0 | Unverified (1 of 14) |

- **Qyrus caught every bug it could reach:** 4 of 4. Two of those (02 and 03) pass all 100 of the fork's unit tests.
- **The builder fixed each caught bug in one round,** and the next Qyrus run confirmed the fix on screen.
- **No wrong verdicts:** no final verdict passed a bug or failed good code.
- **Scenario 05 was not tested, and the system said so.** Qyrus web sessions ran at 1919×992 and could not be resized, so the phone-width bug never appeared. The verifier marked all 8 checks unverified and passed none. The same limit left one check open in scenario 06.
- **The verifier overruled Qyrus in both directions.** It ignored Qyrus step failures that came from Qyrus's own element checks when the screen was correct, and it refused Qyrus PASS claims that had no screenshot.

Cost across all 12 attempts, including the blocked and crashed ones: 17 Qyrus cloud runs, 42 agent calls, $11.50 and about 5 million tokens (mostly cached input), plus $1.68 for three re-judgements. A clean two-round scenario takes two Qyrus runs of 4 to 7 minutes each and about $1.40 of agent calls.

### What "re-judged" means

Scenarios 02 and 03 did not reach their pass inside one clean loop run. In both, the Qyrus run had finished and the evidence existed, but the loop did not have all of it: in 02 it was not downloading Qyrus's visual-check images, and in 03 Qyrus rejected the API key before the download. Once the evidence was fetched, the verifier judged the same saved run again; no new Qyrus run was made. The loop faults found and fixed during the runs:

- The judge was not given the list of screenshot files, and it cannot list a folder.
- Unverified checks were sent to the builder as if they had failed.
- Only the first 100 artifacts of a run were listed.
- Qyrus's separate "visual check" images were not downloaded, and Qyrus takes no ordinary screenshot when it changes a dropdown.
- A failed test's result was lost because the CLI exits non-zero.

The logs for every attempt are in `runs/loop/`, and [RESULTS.md](RESULTS.md) lists them all.

Two things in `runs/loop/` are trimmed for publication. Each `result.json` keeps the run's objective, status, summary, reported issues and step list, without account identifiers or Qyrus's storage paths. And only the 95 screenshots the judge cited in the six final runs are included, out of 544; the "Evidence images" column in RESULTS.md counts the full sets, so rebuilding the table from this repo would show lower numbers there.

## Limits

- **Small sample.** Six scenarios, one clean pass each. Nothing here measures how often the loop succeeds over repeated runs.
- **The bugs were planted by the author,** on an app the agents could read in full. Real regressions are less tidy.
- **No phone-width testing,** for the reason above.
- **The verifier's plan changes every round.** It wrote 6 to 14 checks per round, so two rounds are not the same test.
- **Static hosting only.** Each round force-pushes a build to GitHub Pages and waits for it to go live, so one scenario runs at a time.
- **A person is in the loop by design.** The y/N before each cloud run means this is not unattended CI.

## Feedback for Qyrus

Security and setup:

1. **The setup skill tells the agent to skip checksum checks** when it downloads the `qyrion` binary. A release ships `SHA256SUMS.txt`; the skill should use it.
2. **The `qyrion` macOS binary is not signed with an Apple Developer ID,** so the checksum is the only proof of origin.
3. **A permission rule on `qyrus_tool_call` does not cover the plugin.** The same actions can be run through the `qyrion` CLI in Bash, and setting `QYRUS_MCP_TOOLS=all` or pinning tools exposes them as separate tools. A user who thinks "ask before any Qyrus action" is on has to write several rules to get it.
4. **Installing the plugin at user scope loads it in every session, in every project.** The docs could point out project scope.

Test runs:

5. **A second click at a screen position already clicked is refused** ("the same action was already sent and its effect is not confirmed yet"). A product's Remove button sits where its Add to cart button was, so the most ordinary cart flow was blocked. Asking Qyrus to reload and retry worked once and failed once. The reliable workaround was to re-sort the product list so the buttons move.
6. **Web sessions have no viewport or device option,** and the page could not resize the window either.
7. **Every web run ended as `waiting_user_input` and later `timed_out`, never `completed`,** even when the report said "Objective complete". A script cannot tell a finished run from a stuck one by status.
8. **No ordinary screenshot is taken after a dropdown change.** The proof exists only as a `visual_verify_input` artifact, which is easy to miss.
9. **`sessions artifacts` returns 100 items per page** with a cursor; a note in the help example would save people the bug I hit.
10. **One run placed two orders** when the objective allowed one.
11. **The API key stopped working mid-session** with HTTP 403 `auth_failed` on every call, after about 18 runs in a day. The message does not say whether the key expired, was revoked or hit a limit.

What worked well: the `--final-report` summaries were accurate about what was on screen, runs were fast (4 to 7 minutes for 7 to 14 checks), and the visual checks read exact prices and labels correctly every time.

## Reproduce it

You need Claude Code, Node, Python 3, a Qyrus account with an API key, and a public GitHub repo of your own with Pages serving its `gh-pages` branch.

1. **Install `qyrion` and check it.** Download the binary for your platform and `SHA256SUMS.txt` from the [QQyrus/qyrion releases](https://github.com/QQyrus/qyrion/releases), run `shasum -a 256 -c SHA256SUMS.txt --ignore-missing`, and put `qyrion` on your PATH. This project used 0.5.2-beta.
2. **Install the plugin for this folder only:** `claude plugin marketplace add QQyrus/qyrion`, then, in this folder, `claude plugin install qyrusai-assure@qyrusai-assure --scope project`. This project used 0.5.3-beta.
3. **Save your key** in `~/.config/qyrus/credentials.env` (mode 600) and run the plugin's setup once in a Claude session in this folder.
4. **Get the app:** clone the fork into `shop/` and install its locked dependencies.

   ```bash
   git clone https://github.com/Raghu1508/swag-shop-qyrus.git shop
   cd shop && npm ci --ignore-scripts
   ```
5. **Point the loop at your own repo:** set `start_url` in `loop/config.json`, and replace the repo address and the `/swag-shop-qyrus/` base path in `loop/deploy.sh`.
6. **Try one plan without spending a Qyrus run:**

   ```bash
   python3 -I loop/run.py 01-item-total --plan-only
   ```

7. **Run a scenario, or all of them.** Each Qyrus run asks y/N first.

   ```bash
   python3 -I loop/run.py 01-item-total
   loop/run_all.sh 02-price-sort 03-stale-badge 04-postal-code 05-mobile-checkout 06-remove-all
   ```

8. **Rebuild the results table:**

   ```bash
   python3 -I loop/results.py
   ```

## What is in this folder

| Path | What it holds |
|---|---|
| `.claude/agents/` | The builder and verifier agent definitions |
| `.claude/settings.json` | The permission rules |
| `loop/run.py` | The loop |
| `loop/run_all.sh`, `loop/deploy.sh`, `loop/results.py` | Run several scenarios, publish a build, build RESULTS.md |
| `scenarios/` | One issue file per scenario, plus the patch that plants each bug |
| `shop/` | Not in this repo: the fork of Sauce Labs' sample app, cloned from [Raghu1508/swag-shop-qyrus](https://github.com/Raghu1508/swag-shop-qyrus) |
| `runs/loop/` | Every attempt: plan, objective, unit-test output, Qyrus result, judgement, log, and the screenshots the judge cited |

## Credits

The app under test is a fork of [saucelabs/sample-app-web](https://github.com/saucelabs/sample-app-web), used under its MIT licence. This project is not affiliated with Sauce Labs.
