# Admin Access Review

A local dashboard receives fictional sign-in and admin activity records. Review the records and show where the recorded outcome disagrees with the evidence.

## Start here

Open a terminal in this folder and run python app.py. Open the address it prints. Use Python 3.10 or newer. On Windows, py app.py also works. On macOS or Linux, try python3 app.py.

1. Open Quick example. Select North. Find the sign-in marked Clear even though the verification record was rejected. Compare the row, the findings count and the downloaded report.
2. North should show two rows, with one finding. South appears only when you select South or All workspaces.
3. Open **Full sample**. Try to reproduce one discrepancy with a smaller input. Use **Project guide** to see how the tool should behave.

## What to show

Show one legitimate activity and one finding. Explain what led to each result. Then replay a session whose status changed and show what the reviewer should see at two different times.

Submit the changed project, two repeatable tests and a short explanation. Show the smallest example that failed before your fix. Show another part of the app that still works. Be ready to predict and explain the result on a fresh input. AI tools are allowed.

This project replays fictional evidence. There is no login service, password entry, account data or protected operation.

## How it should work

### Pick the right records

The workspace control selects the target workspace in each report. All shows every report. Show most recent first by minute, with ID ascending when minutes match. Cards reflect the selected list. Findings counts rows marked Review.

### Read the recorded outcome

A row marked denied is Clear. For a recorded action, review a sign-in when verification is rejected. Review an admin change when role differs from admin. Review a change or download when actor_workspace differs from workspace. Review a download unless approval is approved. Use the existing reason labels. A row may have more than one reason.

### Reconstruct session evidence

Use only session records received through known_through, if given. If received is absent, use minute. For each (session, minute, order), retain the highest revision. Missing revision is zero. A retained withdrawn record erases that status change. For a recorded action with a session, use its latest remaining status at or before the report minute. Sort equal minutes by order, with the higher order later. Follow the parent on that status to its own latest status at the same minute. A closed session anywhere on this path adds Closed session once. A missing record ends the path. Stop on a repeated session.

### Share the summary

Export the displayed rows in order, without the evidence column. Keep evidence in the local view. Counts and exported rows must agree with the current selection.
