# NASA Exoplanet Explorer

**Exploratory Data Analysis | Auburn University | INSY 5/6500 — Python for EDA**

## Project overview

This project investigates whether exoplanets discovered in multiplanet systems exhibit different physical and orbital characteristics compared with those discovered in single-planet systems. It combines a Python research notebook with an interactive Streamlit dashboard that retrieves current data directly from the NASA Exoplanet Archive.

The objective is to identify patterns in confirmed exoplanets and explore whether discovery methods may influence the observed differences.

## Data source

- Source: [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- Table: Planetary Systems (`ps`)
- API: [Table Access Protocol (TAP)](https://exoplanetarchive.ipac.caltech.edu/TAP/)
- Saved notebook results: 40,428 raw parameter records, reduced to 6,473 default planet records (3,782 single-planet and 2,691 multiplanet records).
- Selected features: 10 original columns, plus an engineered system type feature.

| Field | Description |
| --- | --- |
| `pl_name`, `hostname` | Planet and host identifiers |
| `sy_snum`, `sy_pnum` | Number of stars and confirmed planets |
| `st_spectype` | Stellar spectral type |
| `pl_bmasse` | Best mass estimate (Earth masses) |
| `pl_dens` | Planet density (retained, not a primary analysis variable) |
| `pl_rade` | Planet radius (Earth radii) |
| `pl_orbper` | Orbital period (days) |
| `pl_orbeccen` | Orbital eccentricity |
| `pl_orbsmax` | Reported orbital distance (AU) |
| `discoverymethod` | Discovery method |

## Research questions

1. Are planets in multiplanet systems generally more or less massive?
2. Do planetary radii differ between single planet and multiplanet systems?
3. Do planets in multiplanet systems have shorter or longer orbital periods?
4. Do the groups exhibit different orbital eccentricities?
5. Do the groups orbit at different distances from their host stars?
6. Does discovery method influence the observed differences between the groups?

## Methodology

The notebook follows an exploratory data analysis workflow:

1. Retrieve the Planetary Systems table through the NASA API.
2. Inspect the dataset, select relevant features, and assess missing values and duplicate records.
3. Retain records with `default_flag == 1` to select the default parameter set for each planet.
4. Engineer `system_type` from `sy_pnum`: one confirmed planet is classified as Single planet; more than one is classified as Multiplanet.
5. Exclude missing or invalid measurements separately for each research question rather than imputing unknown values.
6. Compare descriptive statistics, box plots, scatter plots, and discovery method bar charts. Use medians and logarithmic scales where appropriate for skewed measurements.
7. Examine median masses within Transit and Radial Velocity discovery subsets to explore potential discovery bias.

## Key findings

The following results are from the saved notebook execution, not a guarantee of current live API values.

| Characteristic | Single planet median | Multiplanet median | Usable records |
| --- | ---: | ---: | ---: |
| Mass (Earth masses) | 301.94 | 14.50 | 3,208 |
| Radius (Earth radii) | 2.76 | 2.16 | 4,841 |
| Orbital period (days) | 8.37 | 13.61 | 6,101 |
| Eccentricity | 0.078 | 0.080 | 2,790 |
| Orbital distance (AU) | 0.119 | 0.113 | 3,978 |

The observed single planet group has higher median mass and radius, while the multiplanet group has a longer median orbital period. Median eccentricities and orbital distances are similar.

Transit dominates discoveries in both groups. Among planets with usable mass estimates, the single planet group also has higher median mass within Transit (224.19 versus 8.35 Earth masses) and Radial Velocity (514.88 versus 89.12 Earth masses) subsets. Discovery method proportions alone therefore do not fully explain the observed mass gap. These are descriptive findings, not causal conclusions.

## Interactive Streamlit dashboard

The dashboard complements the notebook by allowing users to explore live NASA data through system type, discovery method, and measurement filters. It includes descriptive statistics, interactive box plots and scatter plots, discovery method comparisons, mass versus radius exploration, missing data summaries, and CSV export.

No local CSV or API key is required for the dashboard. It queries selected columns from the NASA `ps` table using `default_flag = 1`, caches results for one hour, and provides a refresh control. An internet connection is required.

## Run locally

Install Python 3, open a terminal in the repository folder, and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

The activation command above is for macOS/Linux. On Windows PowerShell, use `.venv\Scripts\Activate.ps1` instead.

Open http://localhost:8501 if the browser does not open automatically. Press Ctrl+C in the terminal to stop the application.

## Run the research notebook

Open `Final_Project.ipynb` in [Google Colab](https://colab.research.google.com/) or Jupyter Notebook and run the cells in order. The notebook uses Pandas, NumPy, and Matplotlib and retrieves the archive through the API. If the request fails, it attempts to load `exoplanet_snapshot.csv` from the working directory.

## Repository structure

Recommended final layout (include the snapshot if available):

```text
NASA-Exoplanet-Research/
├── README.md
├── Final_Project.ipynb
├── app.py
├── requirements.txt
└── exoplanet_snapshot.csv
```

The notebook contains the research analysis and interpretations; `app.py` contains the dashboard; `requirements.txt` lists its Python dependencies. The CSV is the notebook's local fallback dataset.

## Limitations and reproducibility

- Missing measurements result in different sample sizes across research questions and may introduce selection bias.
- Discovery and follow-up methods have different detection sensitivities.
- Single-planet systems may contain additional undiscovered planets.
- Planets within the same host system may not be independent observations.
- Some reported orbital distances may represent projected separations; extreme values can influence means.
- The analysis is exploratory and does not establish statistical significance or causality.
- NASA updates the archive over time. Live dashboard and notebook results may differ from saved outputs. Retain the original snapshot for reproducibility; the notebook currently attempts the live API first, so explicitly load the snapshot when a fixed-data reproduction is needed.

## Optional online deployment

The dashboard can also be hosted using [Streamlit Community Cloud](https://share.streamlit.io/). Connect the GitHub repository, select its branch, and specify `app.py` as the entry point. Local execution is supported without online deployment.

## Acknowledge 
AI was used to assist in the creation of this project including but not limited to Google Colab,    Streamlit dashboard, and the Final Paper.

## References

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) — source of planetary data.
- [NASA Exoplanet Archive TAP service](https://exoplanetarchive.ipac.caltech.edu/TAP/) — programmatic data access.
- [Streamlit documentation](https://docs.streamlit.io/) — interactive dashboard framework.
