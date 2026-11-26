# Retail Performance Dashboard

An interactive executive dashboard built with Streamlit, pandas and Plotly. It explores retail sales, profit and customer activity using the Sample Superstore dataset.

## Business questions

- How are sales and profit changing over time?
- Which regions and product categories contribute most to sales and profit?
- Where are discounts associated with weaker profitability?
- Which product sub-categories are generating losses?

## Dashboard features

- Sidebar filters for order year, region, product category and customer segment.
- Five KPI cards: sales, profit, profit margin, orders and unique customers.
- Interactive monthly trend, regional comparison, category contribution and discount/profit visuals.
- Sub-category drilldown with positive and negative profit.
- Automatically generated insight based on the current selection.
- Filtered CSV export and a detail table.
- Empty-state message when no filter selection returns records.

## Dataset

**Sample Superstore** is a widely used educational retail transaction dataset. It contains order-level product lines from US retail sales, including order and shipping dates, customer segment, geography, product category, sales, quantity, discount and profit.

The app downloads the CSV from the public source below on first run and stores it in `data/Sample_Superstore.csv`. It then loads the local file through a relative path and `@st.cache_data`.

Source: [Sample Superstore CSV](https://raw.githubusercontent.com/mikemooreviz/superstore/master/superstore.csv)

## Run locally

Python 3.10 or newer is recommended.

```bash
git clone https://github.com/YOUR-USERNAME/retail-executive-bi.git
cd retail-executive-bi
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install packages and launch:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The first launch needs an internet connection to fetch the CSV. Later launches use the local copy in `data/`.

## Deploy on Streamlit Community Cloud

1. Create a new public GitHub repository and upload this project.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Select **Create app**, choose your repository and branch, and set the main file path to `app.py`.
4. Select **Deploy**. The app downloads the dataset on its first run.
5. Copy the public app URL and add it below.

**Live app:** _Add your Streamlit URL here after deployment._

## Suggested Git commit history

Use small commits with clear Conventional Commit messages rather than one large upload:

```bash
git add README.md requirements.txt .gitignore .streamlit data
 git commit -m "chore: set up project structure and dependencies"

git add app.py
 git commit -m "feat: build interactive retail performance dashboard"

git commit -am "docs: add setup and deployment instructions"
```

## Project structure

```text
retail-executive-bi/
├── .streamlit/
│   └── config.toml
├── data/
│   └── README.md
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Notes

- The dashboard is descriptive, not a forecasting model.
- Profit margin is calculated as total profit divided by total sales for the selected records.
- The 12% margin shown in the KPI card is a reference point for discussion, not a claim about the dataset's official target.
