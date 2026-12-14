# Prospective source-contract preflight

14December2026. Source pin62b1f1162f19a41d428d47c6cd4ca431f098f6f3. Freeze this preflight, reviewed source hashes and runner before execution. This is separate from a future benchmark experiment, not an estimate of benchmark policy performance or a test of the authors' full reported workflow.

Question: do the released submission helper and main game expose the same pending-order information before a hidden shipment outcome is observable?

Nine authored world-pairs: first-order sizes1,7,25 crossed with hidden first-order lead pairs(3,inf),(3,4),(0,inf). Both worlds have two periods, zero demand, profit4,holding1, same item description; first-period order fixed to size and second-period order0. Main game uses actual upstream core/state/environment classes. Helper uses actual simulate_instance and an observer policy that records the supplied kwargs. For the game, inspect its second-period public board and previous arrival log. The (3,inf) and(3,4)worlds have identical visible shipment history by the second decision; their pipeline observations should agree under a history-only contract. The(0,inf)pair has already observed different arrivals and is an allowed-difference control.

Record every world and both API projections. Report per-interface nonanticipation discrepancies among the six equal-history pairs, and keep allowed-difference controls separate. The static source predicts a difference between the interfaces; actual source execution must confirm before any runtime claim. No random seeds, inference, external model APIs or submissions.

The loader skips upstream package initialization/provider exports and registry setup, while executing unchanged reviewed core/state/environment/helper/scorer/OR modules. No framework methods are stubbed. Main CLI guards remain unexecuted; no agent provider is constructed. Source license and exact file hashes retained. Independently compare recorded values with a separate one-order balance identity; preserve first output before repeat. No paper-wide invalidity claim follows from this limited helper discrepancy.
