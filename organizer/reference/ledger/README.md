# LedgerLens

A shop compares the money a payment provider sent with its own sales, refunds and fees. Build a report that explains when and why a payout differs.

## Start here

Open a terminal in this folder and run python app.py. Open the address it prints. Use Python 3.10 or newer. On Windows, py app.py also works. On macOS or Linux, try python3 app.py.

1. Open Quick example. Compare Net with Paid. The bank paid less than expected. Follow the sign of the difference, filter by provider and check the downloaded rows.
2. For Pine, Net is 19 cents and Paid is 18 cents. Difference is −1 cent. Oak appears only under its own provider or All.
3. Open **Full sample**. Try to reproduce one discrepancy with a smaller input. Use **Project guide** to see how the tool should behave.

## What to show

Trace a refund and a correction from input to payout. Replay a correction on both sides of the closing time and show how your report accounts for every cent of the fee.

Submit the changed project, two repeatable tests and a short explanation. Show the smallest example that failed before your fix. Show another part of the app that still works. Be ready to predict and explain the result on a fresh input. AI tools are allowed.

All names and payments are fictional. Amounts are integer minor units. The report expresses money in settlement cents.

## How it should work

### Rebuild each close

For every payout use entries posted through its close hour inclusive. Keep one entry per ID, using the greatest (posted, revision). A retained void entry removes that ID. Exclude retained entries effective after close. Replay the rest by effective hour, then ID. Track refund balances across the whole replay before selecting the payout.

### Validate and match

A refund must reference a preceding sale in the same currency and fit within its remaining original-currency balance. Ignore an invalid refund entirely. Once validated, include entries whose provider and batch match the payout’s provider and ID. Unrelated batches may contain earlier refunds against the same sale.

### Convert and reconcile

Use the rational rate for the currency and day, where day is effective hour divided by 24 rounded down. Multiply each entry and round half up to a whole cent before assigning its sign. Sales add and refunds subtract. Net subtracts the payout fee. Difference is Paid minus Net. Zero is Matched.

### Allocate the fee

Split the fee across positive converted sales in proportion to their converted amounts. Start with whole cents rounded down. Give remaining cents to largest fractional remainders first, breaking ties by entry ID. Omit the breakdown when there are no positive sales.

### Show and export

Filter by provider. Sort by closing time descending and ID ascending for ties. Totals use the visible payouts. Export the exact visible rows, including status.
