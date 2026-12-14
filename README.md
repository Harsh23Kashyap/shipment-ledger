# Shipment Ledger

[Interactive review](https://harsh23kashyap.github.io/shipment-ledger/) · [Paper](https://arxiv.org/abs/2602.12631v2) · [Findings](FINDINGS.md)

What should count as incoming supply when some shipments never arrive? This bounded extension to InventoryBench studies a history-only pending-inventory rule on released synthetic inputs. It also checks a difference between the main game and its submission helper.

On 240 stochastic-lead instances, a six-period envelope increases mean clipped normalized reward from 0.107 to 0.291, with five losses. A simple expanding-demand flow control is stronger on that subset (0.392). Rolling demand plus the envelope is stronger across all 720 released instances. These controls and the negative cases are part of the result.

The website lets a reviewer inspect every saved world, compare seven rules, step through decisions, change one order with later actions fixed, and export a review. Its replay uses the saved future; it is not an adaptive policy rerun or a live inventory system.

## Reproduce

Python 3.12 and Node 24 were used. Create a virtual environment, then:

```sh
python -m pip install -r requirements.txt
python verify_release.py
node check_replay.mjs
python -m http.server 4637 --directory web
```

`verify_release.py` verifies the original scientific seals and runs the source witness, main experiment, independent checker and separate control in a temporary directory. It compares numerical arrays without overwriting the saved results or display projections. The browser arithmetic has 744 upstream-scored fixtures and three hand controls.

## Evidence and scope

- `PROTOCOL.md`, `seal.json`: original primary comparison and frozen inputs.
- `MEAN_CONTROL_PROTOCOL.md`: separate post-launch, pre-inspection control.
- `SOURCE_CONTRACT_PROTOCOL.md`: paired interface witness.
- `analysis/`: complete saved arrays, independent checks, reproduction and display-projection report.
- `data/`: 720 released synthetic worlds plus 48 authored delayed-arrival stresses, with attribution and acquisition hashes.
- `upstream/`: reviewed unmodified MIT-licensed modules, pinned in `PIN.json`.
- `QA.md`: observed interface checks and remaining manual gaps.

Primary source: Baek, Fu, Ma and Peng, *AI Agents for Inventory Control: Human-LLM-OR Complementarity*, arXiv 2602.12631v2. InventoryBench revision `62b1f1162f19a41d428d47c6cd4ca431f098f6f3`. Upstream copyright and license are preserved. This is an independent limited extension, not an endorsement or a reproduction of the paper's human/frontier-model experiments. No real retail data or new human participants were used. No optimal-policy, general safety or universal superiority claim is made.
