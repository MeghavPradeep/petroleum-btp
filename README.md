# Maritime chokepoint disruptions, oil prices and the economy

B.Tech project, interim report. It detects disruptions in daily vessel counts at global chokepoints
and tests whether oil benchmarks, financial markets, the rupee, port imports and Indian consumer
prices moved when they occurred.

Report: [`reports/transmission_report_v4/BTP_report_meghav.pdf`](reports/transmission_report_v4/BTP_report_meghav.pdf).
Where every table, figure and number comes from:
[`reports/transmission_report_v4/SOURCES.md`](reports/transmission_report_v4/SOURCES.md).

## Layout

| Path | Content |
| --- | --- |
| `data/` | Raw data; `data/transmission/` holds cleaned panels and saved results |
| `econ/` | Break detection, test functions and plot style |
| `notebooks/` | Tanker shift detection, data cleaning, constructed measures, whole-sample tests |
| `scripts/` | Downloads, event and monthly tests, report figures and tables |
| `reports/transmission_report_v4/` | LaTeX source, figures, table rows and PDF |
| `tests/` | Checks for `econ/` |
| `references/` | Two cited review papers |
| `BTP_Report_Structure_Guide.md` | The structure the report follows |

## Run

Install the packages in `requirements.txt` (Python 3.12). `data/portwatch_ports_global (1).csv`
is not in git because of its size; download it from the IMF PortWatch Ports dataset before running
notebook 02 or `notebooks/tanker_eda.ipynb`.

The saved results are in the repository, so the figures and tables can be rebuilt directly:

```sh
python scripts/make_report_figures.py
```

To rerun the analysis, run from the repository root in this order:

1. `notebooks/tanker_eda.ipynb`, then `python scripts/build_disruption_findings.py`
2. `notebooks/transmission/` 01, 02, 03 and 05
3. `python scripts/run_extra_tests.py`
4. `python scripts/rerun_granger.py`
5. `python scripts/rerun_event_tests.py` (more than 10 minutes)
6. `python scripts/rerun_other_tests.py`, then `python scripts/rerun_other_tests.py coint`
7. `python scripts/run_extra_tests.py monthly`
8. `python scripts/make_report_figures.py`

Tests: `python -m unittest tests.test_econ`

Compile the report inside its folder: `latexmk -pdf main.tex`
