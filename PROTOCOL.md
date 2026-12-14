# Prospective benchmark protocol — recent-order pipeline envelope

14 December 2026. This main experiment is frozen after the separate nine-pair source-contract preflight and input validation, but before any benchmark policy outcome. The preflight revealed a helper/game observation mismatch; it did not evaluate policy performance. First preflight and repeat are preserved separately.

## Question and inputs

Can a bounded-memory pipeline envelope improve a capped base-stock policy under lost shipments without access to hidden shipment outcomes? What fails when old shipments are merely delayed?

Use all 720 pinned released synthetic InventoryBench instances (10 families ×4 variants ×2 trajectories ×3 cost ratios ×3 lead regimes), five history observations and50decision periods each. Data was validated before outcomes:1440CSVfiles,80distinct demand/history clusters,240instances per lead regime. The 600real instances and all LLM/human results are out of scope. Source pin62b1f1162f19a41d428d47c6cd4ca431f098f6f3.

A separate authored stress set copies every stationary-IID fixed-lead4instance(24cases) twice, replacing all actual leads by8or12 while retaining promisedlead4, demand, history and costs. Thus48stress worlds;768total. No stress world enters the primary comparison. Inputs are data/worlds.json with provenance hashes; no tuning or outcome-based exclusion.

## Information and source fidelity

Main physical transitions execute the unmodified pinned VendingMachineEnv with actual core/state classes. Main policy input is only current public on-hand/pending totals, previous demands, own past orders and initial promisedlead/costs. It never receives actual lead times, pending arrival dates, future demands, instance family or source path. The limited aggregate policy channel is deliberately stricter than the game's per-shipment arrival messages, matching the submission-policy interface. Hidden world data enters only environment transitions.

Use actual ORAgent._calculate_order with the source's ceiling of uncapped quantity and ceiling of cap. Correct source train.csv histories are passed explicitly, rather than the demo CLI's optional default sample fallback. Forecast is all available history unless the arm specifies rolling10. No author frontier-model results or paper headline reproduction is claimed.

## Arms, fixed before outcomes

1. Baseline: visible pending total, all historical demands, original capped base-stock calculation.
2. Envelope6 candidate: effective pending=min(public pending, sum of own orders in the previous6periods); same original forecast/calculation. This is a conservative upper bound on unresolved recent-order mass, not identification of individual lost shipments.
3. Rolling10 control: original public pending; last10available history values for the source forecast.
4. Rolling10+Envelope6: both changes, separating forecast adaptation from pipeline accounting.
5. Envelope12 sensitivity: candidate window12 with original all-history forecast; fixed sensitivity, no selection of a best window after results.
6. Helper-information negative control: original forecast, but the simulator supplies finite-arrival-only pending total exactly as the released helper does. It accesses hidden loss status, violates the intended equal-history contract and is explicitly excluded as a deployable candidate or primary baseline.

All discounted orders remain physically active and can arrive later. No cancellation, deletion of outstanding shipments, cap/critical-fractile tuning or knowledge of the maximum finite lead is supplied to the candidate. Windows6/12 are fixed engineering choices; test their risks rather than interpret them as inferred loss probabilities. Under source deterministic leads0/4 the envelope-only arms should be unchanged because all unresolved finite orders are recent enough; verify this structural control.

## Outcomes and uncertainty

Record every period's public on-hand, public pending, effective pending, recent-order bound, order, arrivals, demand, sales, ending inventory, reward. 768worlds×6arms=4608episodes and230400period decisions.

Primary: mean difference in clipped normalized reward, Envelope6 minus Baseline, on240released stochastic-lead instances. Normalize by p×sum(demand), with raw profit and unclipped ratio also retained. This is the optimistic upper-bound denominator used by the paper and scoring code; do not describe it as a solved optimal policy.

Report wins/ties/losses at1e-12normalized reward, raw-profit differences, overall720results, each lead regime, family and critical-fractile subgroup, and all48stress outcomes. Show rolling10 and combined control even if stronger than the candidate. A descriptive paired cluster bootstrap resamples80demand/history clusters (three cost ratios together),5000replicates,seed887; percentile2.5/97.5. This interval summarizes empirical resampling of the fixed benchmark, not a generalization/safety guarantee. Stress results have no manufactured population interval.

## Gates and preservation

All orders nonnegative integers; no future information to main policy. Every recorded physical trajectory is independently replayed with a separate order-arrival ledger and rescored by unmodified upstream simulate_and_score. Confirm helper-information negative-control actions against actual upstream simulate_instance on every input. Baseline/source formula action equivalence is inherent in calling the unchanged OR calculation; archive the precise source hash.

Verify prefix invariance using matched future-demand/hidden-loss modifications before any observation differs; main arms must agree, helper-information control is expected to fail for loss-vs-delay. Verify frozen input/source hashes and deterministic0/4envelope controls. Separate any source-contract discrepancy from author-reported experiment validity. No source-paper refutation or human/LLM complementarity claim.

Preserve first results before fresh reproduction. Fresh scientific arrays and summaries must agree numerically within1e-10; descriptive runtime is excluded. Independent checks compare every step/score to tolerances1e-9absolute+relative. Failures/amendments remain explicit. No upstream submissions, email, API credentials or paid model calls. Publish only after independent checks, native UI/application tests and exact-release hosting proof.

### Fixed prefix fixtures and recorded columns

Before benchmark scoring, compare five-period authored worlds with history[100,100,100,100,100], demand100eachperiod, p4,h1,promised2. WorldAactualleadsall3; WorldBalllost; WorldCsameleadsasA, demands[100,100,100,999,0]. Through decision4, A/Bhave the same observed arrival history and A/Chave the same observed demand history. Five history-only arms must have equal action prefixes; the helper-information control must expose its loss-vs-delay discrepancy and must not be interpreted as a deployable gain. These fixtures were fixed from the source-contract issue before main scoring, not selected from scored benchmark paths.

Period trace columns: on_hand, game_pending, reported_pending, effective_pending, recent_order_bound, order, arrivals, demand, sales, ending_inventory, reward. The negative control's reported_pending is explicitly privileged, while game_pending remains the actual public ledger. Other arms report the ordinary public total. Full array shapes and score columns are saved alongside summaries.
