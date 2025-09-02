import json
import csv
from datetime import datetime
import uuid

json_deployments_file = 'buildkite_deployments.json'
pull_requests_file = 'github_pull_requests.csv'
output_csv_file = 'linked_data.csv'

with open(json_deployments_file, 'r') as f:
    json_deployments = json.load(f)

pull_requests = {}
with open(pull_requests_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row.get('merge_commit_sha'):
            pull_requests[row['merge_commit_sha']] = row

processed_deployments = []

for dep in json_deployments:
    dep_data = {
        "id": dep.get('id', str(uuid.uuid4())),
        "pipeline": dep.get('pipeline'),
        "branch": dep.get('branch'),
        "state": dep.get('state', '').lower(),
        "created_at": dep.get('created_at'),
        "source": "buildkite_main",
        "commit": dep.get('commit'),
        "total_lead_time_hhmmss": "",
        "pr_lead_time_hhmmss": "",
        "pipeline_lead_time_hhmmss": "",
        "pr_merged_time": "",
        "first_code_committed_time_in_pr": "",
        "pr_created_time": "",
        "build_number": "",
        "pull_number": "",
        "job_start_time": "",
        "pipeline_start_time": "",
        "non_workdays_hours": "",
        "valid": "",
        "revert": "",
        "repo_name": "",
        "pipeline_step": "",
        "organization": "",
        "no_pr_committed_time": ""
    }

    if dep_data['commit'] and dep_data['commit'] in pull_requests:
        pr_info = pull_requests[dep_data['commit']]
        dep_data['pr_merged_time'] = pr_info.get('merged_at', '')
        dep_data['first_code_committed_time_in_pr'] = pr_info.get('first_commit_at', '')
        dep_data['pull_number'] = pr_info.get('pr_id', '')

    processed_deployments.append(dep_data)


def get_created_at_datetime(deployment):
    try:
        return datetime.fromisoformat(deployment['created_at'].replace('Z', '+00:00'))
    except (KeyError, ValueError):
        return datetime.min

processed_deployments.sort(key=get_created_at_datetime, reverse=True)

csv_columns = [
    "id", "pipeline", "branch", "state", "created_at", "source", "commit",
    "total_lead_time_hhmmss", "pr_lead_time_hhmmss", "pipeline_lead_time_hhmmss",
    "pr_merged_time", "first_code_committed_time_in_pr", "pr_created_time",
    "build_number", "pull_number", "job_start_time", "pipeline_start_time",
    "non_workdays_hours", "valid", "revert", "repo_name", "pipeline_step",
    "organization", "no_pr_committed_time"
]

with open(output_csv_file, 'w', newline='') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=csv_columns)
    writer.writeheader()
    for data in processed_deployments:
        writer.writerow(data)

print(f"Linked deployment data saved to {output_csv_file}")
print(f"Total linked deployments: {len(processed_deployments)}")
