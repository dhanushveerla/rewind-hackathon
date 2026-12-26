# Private issue map

Each starter contains ten intentional defects. The automated comparisons check each issue independently, then compare both combined inputs. Use the full browser and a live input for grading.

Easy checks are worth 2 each. Hard checks are worth 5 each. Expert checks are worth 6 each.

## Admin Access Review

| Check | Tier | Observable evidence |
|---|---|---|
| 1. Workspace filter | Easy | Choose North. Exclude all South target records. |
| 2. Activity order | Easy | Read newest first. Break equal times by ID. |
| 3. Finding count | Easy | Count actual findings. Keep clear records visible. |
| 4. Shareable export | Easy | Download visible rows without their detailed evidence. |
| 5. Sign-in evidence | Hard | Flag a recorded sign-in with rejected verification. |
| 6. Privileged action evidence | Hard | Flag a recorded admin change by an editor. |
| 7. Workspace evidence | Hard | Flag actor and target workspace disagreements. |
| 8. Download approval | Hard | Flag a recorded download with approval still pending. |
| 9. Historical session status | Expert | Use the status valid at that time and known by the audit cutoff. |
| 10. Session lineage | Expert | Follow multiple ancestors at the report time. Handle a cycle. |

## StockCast

| Check | Tier | Observable evidence |
|---|---|---|
| 1. Store view | Easy | Show only plans for the selected store. |
| 2. Plan order | Easy | Sort by plan ID even if product names sort differently. |
| 3. Backtest metric | Easy | Divide total absolute error by plans with known actuals. |
| 4. Order export | Easy | Export positive order quantities only. |
| 5. Training window | Hard | Exclude target-day, future and out-of-window daily sales. |
| 6. Store history | Hard | Keep the same SKU at another store out of history. |
| 7. Demand estimate | Hard | Use the requested nearest-rank quantile. |
| 8. Pack rounding | Hard | Round up to whole packs before budget allocation. |
| 9. Historical revisions | Expert | Apply late revisions or withdrawals only after their arrival. |
| 10. Budget allocation | Expert | Beat the greedy order. Respect packs, cost and stable ties. |

## PrintFlow

| Check | Tier | Observable evidence |
|---|---|---|
| 1. Queue view | Easy | Apply the status filter to the visible job table. |
| 2. Queue order | Easy | Sort by queue priority, then job ID. |
| 3. Printed-page total | Easy | Count printed pages of completed jobs. |
| 4. Dispatch export | Easy | Download the shown jobs with their printer column. |
| 5. Replay cutoff | Hard | Do not apply effective events after the replay time. |
| 6. Cancelled jobs | Hard | Do not restart a cancelled job on a later start event. |
| 7. Attempt matching | Hard | Ignore completion from a previously expired attempt. |
| 8. Printer fit | Hard | Assign only printers that support the required mode. |
| 9. Replay ordering | Expert | Respect event order, revision, receipt cutoff and withdrawal. |
| 10. Throughput under scarcity | Expert | Maximize use of specialized printers before applying ties. |

## LedgerLens

| Check | Tier | Observable evidence |
|---|---|---|
| 1. Provider view | Easy | Select only payouts for the chosen provider. |
| 2. Batch order | Easy | Sort newest close first and break ties by ID. |
| 3. Signed difference | Easy | Show an underpayment as a negative difference. |
| 4. Reconciliation export | Easy | Export the visible rows including their status. |
| 5. Revision precedence | Hard | Use the latest revision of the entry eligible for the close. |
| 6. Refund balance | Hard | Reject refunds that exceed the remaining original balance. |
| 7. Currency rounding | Hard | Round the converted value of each entry half up. |
| 8. Provider and batch key | Hard | Match the provider and batch together. |
| 9. Payout closing snapshot | Expert | Apply posting and effective time cutoffs before reporting. |
| 10. Fee remainder | Expert | Distribute the remaining fee cents by remainder and ID. |
