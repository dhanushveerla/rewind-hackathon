# RE:WIND organizer kit

Share the four starter ZIPs by track. This kit contains reference implementations, private tests, live inputs and the issue map. Keep it with the panel.

## Run the event

- **9:50** Give each team its project ZIP. Ask them to open Start.pdf, run the app and follow Quick example. Python 3.10 or newer and a current browser are enough.
- **12:30** Collect one reproducible failure, the expected result, a traced record and a prediction about another action the change may affect.
- **1:15** Open the integration round. Give the track an unseen but valid JSON input with a different ordering, cutoff, budget, or provider. For a ready-to-run input use before.json from its Live folder. Keep after.json private for the defense.
- **2:30** Freeze the project and tests. Teams submit run instructions and summarize the remaining limitations.
- **Judging** Run the technical checks, then verify the browser and original and cross-workflow tests. Give each team five minutes for the demo and two for the defense. Ask a randomly chosen teammate to predict the result on after.json before running it. Use the same input pair and question within a track.

## Score out of 100

Open the matching tab in REWIND-Evaluation.xlsx and enter one agreed score per row. Results rolls up four teams in each track. Break a tie on live points. If still tied, ask the same extra question and record the panel decision.

| Area | Points | Evidence |
|---|---:|---|
| 4 easy repairs | 8 | Fit the workflow, result and saved output to the product rules. |
| 4 hard repairs | 20 | Fix decisions across conditions and records. |
| 2 expert repairs | 12 | Reconstruct historical state or solve the allocation with all constraints. |
| Diagnosis | 20 | Minimal example, evidence of cause, tested alternative and a predicted interaction. |
| Regression tests | 20 | Before/after reproduction and a test that crosses two behaviors. |
| Live defense | 20 | Predict the output before running it and explain the observed result. |

Give full repair points for four passing comparisons and demonstrated behavior. Give partial credit for a defensible implementation that passes at least two of the four cases and explain what remains. Use 1 of 2, 2 of 5, or 3 of 6. For diagnosis, tests and live defense, give half credit where the evidence is incomplete. An integrated result supports regression scoring. A single remaining fault should not erase unrelated repair marks.

## Run the private checks

Use an isolated offline machine or disposable VM with no secrets or personal files. The checker imports the team's Python code. Keep a read-only copy of this kit and start fresh for each submission. The checker limits what it compares, while the VM contains the submitted program.

From the organizer folder run:

    python checks.py printflow /path/to/participant/project 491

Replace printflow with access, forecast, printflow or ledger. Use the same seed within a track. On Linux, prepend `timeout 15s` so a stuck process does not block the judging queue. The first ten groups compare fields relevant to each issue. The last group runs two mixed cases. Review each failure to distinguish dependencies, output differences and actual defects.

The master folder contains the judging functions. The reference folder contains repaired apps. The starter uses `engine.run(batch)` and returns rows, cards and export, plus plan or fees where applicable. Accept equivalent implementations after checking behavior in the browser. Never reveal the answer files to participants.

Generate a fresh private set with:

    python live.py 932 Live-932

Read Prompt.txt to the team and share the inputs at their scheduled steps. Keep the answer JSON files on the panel machine.

## Check difficulty before the event

Run a blind pilot with one junior pair and one senior pair per track. Provide only the same materials contestants get. Let them use their own AI tools and time each milestone from launch: first reproducible issue, first verified fix, four easy repairs, all ten repairs with regression evidence, and successful live prediction. Record the total at 15 minutes and again at 60. Log the tool, team experience and what remains unfinished.

Keep quick wins. If a senior pair clears the whole track and defends it in 15 minutes, increase the depth of the expert checks and pilot again. Treat the correct answer, its verification and the team's explanation as separate evidence.
