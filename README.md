# Distribution Network Simulation: 3 Regional DCs vs 1 Central DC

An MSc Logistics & Supply Chain Management project (module: Supply Chain Modelling and Simulation, Sheffield Hallam University, 2022). The networks were simulated in LLamasoft Supply Chain Guru.

This repository holds my own re-analysis of the simulation output in Python. It does not contain the Supply Chain Guru model files, which need a licence to open, or the submitted report.

## The question

Should a UK distribution network use three regional distribution centres or a single central one?

| | Network A (3 DC) | Network B (1 DC) |
|---|---|---|
| Structure | W London warehouse supplying DC Birmingham, DC Leeds and DC Glasgow | W London warehouse supplying DC Sheffield |
| Product | One product | One product |
| Weekly demand | 8,960 units (Birmingham 1,190, Leeds 3,850, Glasgow 3,920) | 8,960 units |
| Simulation | 4 replications | 4 replications |

## Results

Means of the 4 replications of each network (`python analysis.py`):

| Metric | 3 DC | 1 DC | 1 DC vs 3 DC | Welch p-value |
|---|---|---|---|---|
| Inventory carrying cost | 7,941 | 9,536 | +20.1% | 0.075 |
| Total revenue | 22,769,500 | 22,791,950 | +0.10% | 0.54 |
| Total profit | 22,761,559 | 22,782,414 | +0.09% | 0.57 |
| Total demand (units per run) | 115,134 | 115,245 | +0.10% | 0.54 |

Service, as reported in the project: no lost demand in either network. Fill rate was 100% in all runs except two of the 3-DC runs (99.9%). The 3-DC network had backorders at Birmingham and Glasgow (rate 0.022), and the 1-DC network had none.

### How to read this

- **The 3-DC network carried about 20% less inventory cost**, but with only 4 runs per network the difference is not statistically significant at the 5% level (p = 0.075).
- **The profit difference (about 0.1%) is noise.** Revenue tracks demand, which varies randomly between replications, and the 1-DC runs happened to see about 0.1% more demand. It is not evidence that one network earns more.
- **Transport cost was not modelled** because no transport data was available. Total cost here is inventory carrying cost only, so this cannot be a full recommendation. The original conclusion was that more data is needed.

![Inventory carrying cost by replication](results/inventory_cost.png)

## Safety stock correction

The original report calculated safety stock as `SS = Z × σd × √LT` with Z = 0.95, which is the service level itself. The multiplier should be the normal quantile of the service level, **z = 1.645** for 95%. This understates safety stock:

| Site | Safety stock (report) | Safety stock (corrected) | Reorder point (report) | Reorder point (corrected) |
|---|---|---|---|---|
| DC Birmingham | 5 | 9 | 176 | 179 |
| DC Leeds | 17 | 30 | 567 | 580 |
| DC Glasgow | 18 | 31 | 578 | 591 |
| W London / DC Sheffield | 41 | 70 | 1,319 | 1,350 |

Reorder quantity is lead time × average daily demand, the convention used in the original coursework (not an economic order quantity).

## Data

Both CSV files were transcribed by hand from the project's output tables and report. They are not exported from the model files.

- `data/network_summary.csv`: simulation output per replication
- `data/site_demand.csv`: demand, lead time and the reorder-point figures as originally reported

## Run it

```bash
pip install -r requirements.txt
python analysis.py
```

## My contribution

[Fill in before publishing: what you personally did on the project, for example building the model, the reorder-point calculations, or the analysis. This repository's Python re-analysis is my own work.]

## Limitations

- 4 replications per network is a small sample.
- One product, constant lead time, and demand variation assumed at the report's values.
- No transport, facility or labour costs, so no full cost-to-serve comparison.
