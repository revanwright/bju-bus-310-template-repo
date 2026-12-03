# AI Disclosure

- **AI tool used:** Claude (Anthropic), working as an agent with access to this repository and a read-only copy of the course RideShare database.
- **Summary of prompts:** I gave Claude my submitted central question (airport vs. non-airport fare per km, and the surcharge / long-trip pricing / no-change decision) and asked it to carry out the final project plan: reproduce the class baseline, run the central t-test and the branch analyses (trip length, city, per-minute fare, surge, driver cancellations), size the decision in dollars, build the Streamlit dashboard, and write the README so the work can be re-run.
- **Parts of the work the AI built:** All SQL queries in `queries/`, all Python scripts in `analysis/`, the result files in `data/`, the dashboard in `app.py`, and the README and AGENTS.md text. I chose the business question, the airport segment definition and the decision options, and I reviewed the results and the recommendation.
