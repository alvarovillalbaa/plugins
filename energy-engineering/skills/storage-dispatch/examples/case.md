# Compare storage dispatch strategies · synthetic example

Last updated: 2026-12-29

> Starting at 5 kWh with a 2 kWh reserve, can the model deliver 3 kW for one hour at 90% discharge efficiency?

The request draws about 3.33 kWh from storage and leaves about 1.67 kWh. The schedule violates the reserve. Under the simplified assumptions, at most 2.7 kWh can be delivered before hitting the reserve, subject to the separate power limit. Reprice only a feasible schedule.

## Outside this scope

> Explain why yesterday's meter totals disagree.

Use energy-balance for meter reconciliation.
