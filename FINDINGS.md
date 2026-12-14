# Shipment Ledger — results and boundaries

This is a source-backed operational extension to Baek, Fu, Ma and Peng's InventoryBench work (arXiv 2602.12631 v 2), using only its released synthetic inputs. It does not reproduce the paper's frontier-model or human experiments.

## A source contract that changes what a policy knows

At pinned revision 62 b 1 f 1162 f 19 a 41 d 428 d 47 c 6 cd 4 ca 431 f 098 f 6 f 3, the main game keeps lost orders in its public in-transit total until an arrival is observed. The submission helper omits lost orders immediately. In nine authored paired fixtures, six pairs have the same visible history before the second decision. The helper exposes different pipeline totals in three of those pairs; the main game does not. A repeat produced the same output byte for byte.

This is a discrepancy between the two released interfaces, not proof that the reported experiments used the helper or that the paper's results are invalid. The main study uses the main game's ordinary observation contract. A helper-information arm is explicitly privileged and is not a deployable policy.

## Registered operational extension

The six-period envelope replaces planning pending inventory by the smaller of the observed total and the sum of orders placed in the previous six periods. It uses no hidden lead times and does not cancel old shipments. The recent-order sum is an upper bound on unresolved recent-order mass, not identification of particular lost shipments. This intentionally limited policy uses the aggregate information available in the submission interface.

Across the 240 released synthetic stochastic-lead instances, clipped normalized reward changes from 0.1068344 to 0.2914418: a mean increase of 0.1846074(18.46 percentage points), with 235 wins and 5 losses. The descriptive paired 80-cluster bootstrap interval is[0.1745192,0.1942433]. It is empirical resampling of a fixed benchmark, not a safety or population guarantee. The original baseline and both envelope-only arms are unchanged on all 480 deterministic-lead controls, as expected from their construction.

Across all 720 released synthetic instances, the envelope score is 0.5483910 versus 0.4868552 baseline. Rolling-ten-period demand estimation plus the envelope is stronger overall at 0.5705165. Do not claim the envelope alone is the best method.

## A stronger simple control in the lost-shipment subset

An expanding-historical-mean ordering control was registered after the original run launched and before its policy outcomes were inspected. It was executed and checked separately, without changing the original primary comparison. It ignores inventory and orders the exact integer ceiling of the expanding demand mean.

This control is stronger on the stochastic subset(0.3917366 versus 0.2914418 for Envelope 6), but weaker across the full 720 case suite(0.4328632 versus 0.5483910). Thus there is no universal method recommendation. It is not a tuned constant-order policy or a new optimization algorithm. Timing and the separate registration are retained in private commit history.

## Delayed-arrival stresses did not produce the expected average reversal

Forty-eight authored worlds copy all 24 stationary fixed-lead 4 cases with actual lead times changed to 8 or 12 and promisedlead kept at 4. Envelope 6 improves the mean versus baseline for both stresses:0.4893710 versus 0.4523684 atdelay 8, and 0.4364179 versus 0.2832889 atdelay 12. There are 5 individual regressions atdelay 8 and 1 atdelay 12. Report those losses, but do not portray the stresses as demonstrating average harm. The flow control is stronger on both stress averages. Future work should broaden delayed-batch and demand-collapse tests; those tests were not run here.

## What ran and how it was checked

- Main:768 worlds,6 arms,4,608 episodes,230,400 period decisions.
- Separate control:768 episodes and 38,400 period decisions.
- Total:5,376 episodes and 268,800 recorded decisions.
- Every main trajectory independently replayed from a separate arrival ledger and rescored by the unchanged upstream scorer. Every privileged-control action sequence matches the actual upstream helper on all 768 inputs. Zero state/score error; no independent ceiling-boundary discrepancies.
- All 768 flow-control episodes independently replayed, their rational-mean orders checked, and scored by the same unchanged source scorer.
- All main history-only action prefixes remain invariant before changed future demand or hidden shipment outcomes are observable. The privileged control fails the hidden-loss prefix test as expected.
- Fresh scientific arrays have maximum difference 0; summaries and checker reports are byte-identical locally. Runtime is descriptive and excluded from reproduction comparisons. Main 21 and additional-control 6 sealed-file inventories remain unchanged(the inventories overlap).

The denominator is profit-per-unit times total demand, an optimistic upper bound. The source code calls it perfect foresight, but it is not a separately solved optimal policy. Clipped scores, raw profit, service and unclipped ratios are retained.

## Limits

No real H&M/Kaggle inputs, new human participants, paid/model calls, population inference, physical shipments or operational safety claim. One source revision,50 period horizons, fixed windows and a limited authored stress set. Source main-game arithmetic and integer rounding are retained. The policy uses less shipment-specific information than the main game's full text interface. The extra flow control is a separately registered pre-inspection comparison, not part of the original primary. The website is a retrospective review tool, not a live inventory service.
