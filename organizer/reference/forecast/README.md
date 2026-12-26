# StockCast

A shop uses recent sales to decide how much stock to order. Different stores sell different quantities. Keep the prediction, the spending limit and the order file consistent.

## Start here

Open a terminal in this folder and run python app.py. Open the address it prints. Use Python 3.10 or newer. On Windows, py app.py also works. On macOS or Linux, try python3 app.py.

1. Open Quick example. Change the store and inspect the plans. Compare the forecast with the actual quantity where one is available. Download the proposed order.
2. East has two plans. The Yam plan forecasts three units. It requests one pack of four.
3. Open **Full sample**. Try to reproduce one discrepancy with a smaller input. Use **Project guide** to see how the tool should behave.

## What to show

Show one old plan and explain which sales records it could have known about. Change the available spend and show a plan that buys less while improving the amount of demand covered.

Submit the changed project, two repeatable tests and a short explanation. Show the smallest example that failed before your fix. Show another part of the app that still works. Be ready to predict and explain the result on a fresh input. AI tools are allowed.

The supplied model is a quantile of recent sales. Keep it offline and reproducible.

## How it should work

### Choose the history

For each plan select the same SKU and store. Use the seven calendar days before the target day. Include records with arrival on or before the plan’s as_of day. Within each sales day keep the largest pair (arrival, revision). A retained row with null units withdraws that day. History counts days with a value. Missing days and withdrawn days contribute no observation.

### Forecast and request

Sort retained unit counts from low to high. Use the item at 1-based index ceil(quantile × count). With no data, forecast zero. Shortage is forecast minus on_hand, with a minimum of zero. Request the fewest whole packs covering the shortage.

### Build the order

Use the budget for the displayed plans only. Consider all allocations of zero or more whole packs up to each request. Maximize the sum of weight × min(quantity ordered, shortage). Prefer lower spend on ties. If still tied, prefer more units on the earliest plan ID that differs. Prices are positive integer cents per unit. Typical inputs have up to 18 plans and a 10,000-cent budget.

### Show and export

Filter plans by store and sort by ID. Mean error is mean absolute forecast error across rows with actuals, to two decimals. No actuals gives no value. Units to buy and Spend use chosen quantities. Export only positive orders, with id, store, item and order.
