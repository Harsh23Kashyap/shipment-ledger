# Data and code attribution

Baek, Fu, Ma and Peng, InventoryBench, source repository https://github.com/TianyiPeng/InventoryBench at62b1f1162f19a41d428d47c6cd4ca431f098f6f3. Source paper arXiv2602.12631v2 (2026). Only the720released synthetic instances are used. No H&M/Kaggle real data, human participant records, LLM reasoning logs or model outputs are redistributed or evaluated.

The repository's root MIT license is preserved unchanged in upstream/LICENSE, including its2025LeonGuertler copyright. Upstream/PIN.json binds every unchanged copied source module. Our small loader avoids provider initialization; it does not replace framework methods.

worlds.json is an adaptation of synthetic CSVdata: it retains history, demand, actual lead trajectories, costs and promisedlead while removing repeated descriptions/dates unused by these numeric policies. input-manifest.json records all1440sourceCSV hashes and paths. Forty-eight additional worlds are explicitly authored modifications: stationary fixed-lead4inputs with actual leads changed to8or12. These are stress fixtures, not additional released benchmark data. No policy outcome was used to choose inputs.
