# PrintFlow

A print room sees jobs wait, start, finish or get cancelled. Rebuild the queue from its activity and send as many waiting jobs as possible to suitable free printers.

## Start here

Open a terminal in this folder and run python app.py. Open the address it prints. Use Python 3.10 or newer. On Windows, py app.py also works. On macOS or Linux, try python3 app.py.

1. Open Quick example. Switch the status filter to Done. Look at the printed-page count. Download the queue and compare it with the jobs that are visible.
2. The completed Guide has five printed pages. Done shows only that job. The upcoming assignment suggestions stay available when the table is filtered.
3. Open **Full sample**. Try to reproduce one discrepancy with a smaller input. Use **Project guide** to see how the tool should behave.

## What to show

Run the same activity in two file orders. Then make an earlier attempt finish after a retry starts. Show the correct queue and explain how your dispatch uses both printers.

Submit the changed project, two repeatable tests and a short explanation. Show the smallest example that failed before your fix. Show another part of the app that still works. Be ready to predict and explain the result on a fresh input. AI tools are allowed.

The app simulates a print room. It does not contact printers. The time control moves through the supplied activity.

## How it should work

### Replay the activity

Start all listed jobs in Waiting. queued is a priority number. Read events by tick, then sequence, then ID ascending, through as_of inclusive. If received_through is given, first keep events received through that time. Missing received is zero. For each ID select the highest revision. Missing revision is zero. A selected event with withdrawn set to true erases that event. Identical deliveries still apply once. Every event refers to a listed job.

### Keep each attempt separate

Start can move a Waiting job to Printing. Cancel may stop a Waiting or Printing job and clears its printer. Done and Cancelled are terminal. expired or finished applies only to a Printing job on the same attempt. Expired clears its printer and returns it to Waiting. Finished sets Done, retains the printer for the report and counts the job pages once.

### Dispatch idle printers

A printer with a Printing job is busy. Give at most one Waiting job to each idle printer that supports its mode. Maximize the number assigned. Compare equal-size schedules in queue order (queued then job ID). At the first difference prefer assigning that job, then prefer the lower printer ID. Use up to eight printers.

### Show and export

Order rows by queued, then ID. Filter the table by job status. Keep the summary and dispatch plan for the whole room. Export the shown rows as id, state and printer in table order. Use a dash for an empty printer.
