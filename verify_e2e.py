import pandas as pd
import json

linked_deployments_df = pd.read_csv('linked_data.csv').sample(n=10, random_state=1)
prs_df = pd.read_csv('github_pull_requests.csv')

all_verified = True
with open('buildkite_deployments.json', 'r') as f:
    deployments_data = json.load(f)
    if len(deployments_data) > 0 and isinstance(deployments_data[0], list):
        deployments_data = deployments_data[0]

deployments_df = pd.json_normalize(deployments_data, record_path=['jobs'], meta=['id', 'pipeline', 'branch', 'state', 'created_at', 'commit'], record_prefix='job_')
deployments_df = deployments_df.rename(columns={
    'id': 'deployment_id',
    'pipeline': 'pipeline_name',
    'state': 'deployment_state',
    'created_at': 'deployment_created_at',
    'commit': 'commit_sha',
    'job_finished_at': 'production_job_finished_at'
})

for index, row in linked_deployments_df.iterrows():
    deployment_id = row['deployment_id']
    commit_sha = row['commit_sha']
    pr_id = row['pr_id']

    # Verify against deployments data
    matching_deployment = deployments_df[deployments_df['deployment_id'] == deployment_id]
    if not matching_deployment.empty:
        production_deployment_record = matching_deployment[matching_deployment['job_name'] == ':rocket: Production']
        if not production_deployment_record.empty:
            deployment_record = production_deployment_record.iloc[0]
            verification_passed = True
            
            if row['deployment_state'] != deployment_record['deployment_state']:
                print(f'Row {index+1}: FAILED - Mismatch in deployment_state for deployment {deployment_id}')
                verification_passed = False

            if row['deployment_created_at'] != deployment_record['deployment_created_at']:
                print(f'Row {index+1}: FAILED - Mismatch in deployment_created_at for deployment {deployment_id}')
                verification_passed = False

            if pd.notna(row['production_job_finished_at']) and row['production_job_finished_at'] != deployment_record['production_job_finished_at']:
                print(f'Row {index+1}: FAILED - Mismatch in production_job_finished_at for deployment {deployment_id}')
                verification_passed = False
        else:
            print(f'Row {index+1}: FAILED - Production job not found for deployment {deployment_id}')
            verification_passed = False

    else:
        print(f'Row {index+1}: FAILED - Deployment {deployment_id} not found in buildkite_deployments.json')
        verification_passed = False

    # Verify against pull request data
    matching_pr = prs_df[prs_df['pr_id'] == pr_id]
    if not matching_pr.empty:
        pr_record = matching_pr.iloc[0]

        if row['pr_merged_at'] != pr_record['merged_at']:
            print(f'Row {index+1}: FAILED - Mismatch in pr_merged_at for PR {pr_id}')
            verification_passed = False

        if row['pr_first_commit_at'] != pr_record['first_commit_at']:
            print(f'Row {index+1}: FAILED - Mismatch in pr_first_commit_at for PR {pr_id}')
            verification_passed = False
    else:
        print(f'Row {index+1}: FAILED - PR {pr_id} not found in github_pull_requests.csv')
        verification_passed = False

    if verification_passed:
        print(f'Row {index+1}: VERIFIED - All columns are correct for deployment {deployment_id} and PR {pr_id}')
    else:
        all_verified = False

print('\n----------------------------------------')
if all_verified:
    print('All 10 rows verified successfully.')
else:
    print('Some rows failed verification.')
