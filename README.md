# DORA Metrics Scripts 🚀

This repo contains a bunch of little scripts I use. Think of it as my utility helper to:

- Export data from GitHub + Buildkite
- Link builds with PRs
- Calculate Change Lead Time + Pipeline Lead Time percentiles
- Generate weekly + summary reports
- And even play QA, verifying that the linked deployments + metrics are actually correct (because I care about quality) 🎯

It’s not super polished (you’ll probably need to tweak bits to fit your setup), but I’m sharing it here for anyone curious about how to DIY DORA metrics when you don’t have a shiny 3rd-party tool at hand.

## List of Scripts

Here’s what’s in the toolbox:

- [export_buildkite_deployments.sh](export_buildkite_deployments.sh): Pulls builds + jobs from Buildkite (main branch, date range). Think of it as the “deployment frequency + lead time data sources" script.
- [get_pull_requests.sh](get_pull_requests.sh): Fetches merged PRs (with merged date, first commit, merge commit SHA). Required for figuring out Change Lead Time + Pipeline Lead Time.
- [link_pr_and_deployment.py](link_pr_and_deployment.py): Takes Buildkite json (main branch builds) and a PR csv, connects them by commit SHA, and saves to CSV.
- [generate_report.py](generate_report.py): Cleans + links the data, then calculates p25 / p50 / p75 stats and deploy medians by week. Perfect for spotting trends over time 📈
- [generate_summary_report.py](generate_summary_report.py): Rolls everything into a neat summary with overall percentiles + median deploys ✨
- [verify_e2e.py](verify_e2e.py): Takes a random sample, checks each row against Buildkite json and GitHub PR csv, and shouts if anything’s off. Super useful for double-checking the linkage logic.

## How to Use

1.  **Prerequisites:**
    - Ensure you have `bash`, `python3`, and `jq` installed.
    - Install necessary Python libraries: `pip install pandas`.
    - Configure your API tokens as environment variables: `export API_TOKEN="your_buildkite_token"` and `export GITHUB_TOKEN="your_github_token"`.
    - Update the hardcoded variables (like org, repo, and pipeline names) in the `.sh` scripts.

2.  **Export data:**
    - Run `bash export_buildkite_deployments.sh` to get deployment data (`buildkite_deployments.json`).
    - Run `bash get_pull_requests.sh` to fetch pull request information (`github_pull_requests.csv`).

3.  **Link deployments with PRs:**
    - Run `python3 link_pr_and_deployment.py` to generate `linked_data.csv`.

4.  **Generate reports:**
    - Run `python3 generate_report.py` to create the weekly report.
    - Run `python3 generate_summary_report.py` for a summary report.

5.  **Verify data (optional):**
    - Run `python3 verify_e2e.py` to sample the data and check for correctness.
