
import pandas as pd
from datetime import datetime, timedelta

df = pd.read_csv('linked_data.csv')

df['change_lead_time'] = df['change_lead_time'].astype(str).str.replace('"', '').str.replace(', ', ' ')
df['pipeline_lead_time'] = df['pipeline_lead_time'].astype(str).str.replace('"', '').str.replace(', ', ' ')

def to_timedelta(s):
    return pd.to_timedelta(s, errors='coerce')

df['change_lead_time'] = to_timedelta(df['change_lead_time'])
df['pipeline_lead_time'] = to_timedelta(df['pipeline_lead_time'])

df['pr_first_commit_at'] = pd.to_datetime(df['pr_first_commit_at'], format='mixed', utc=True)
df['year'] = df['pr_first_commit_at'].dt.isocalendar().year
df['week'] = df['pr_first_commit_at'].dt.isocalendar().week

weekly_report = df.groupby(['year', 'week']).agg(
    total_deployments=('deployment_id', 'count')
)

median_weekly_deployments = weekly_report['total_deployments'].median()

p25_change_lead_time = df['change_lead_time'].quantile(0.25)
p50_change_lead_time = df['change_lead_time'].quantile(0.5)
p75_change_lead_time = df['change_lead_time'].quantile(0.75)

p25_pipeline_lead_time = df['pipeline_lead_time'].quantile(0.25)
p50_pipeline_lead_time = df['pipeline_lead_time'].quantile(0.5)
p75_pipeline_lead_time = df['pipeline_lead_time'].quantile(0.75)

summary_data = {
    'metric': ['median_weekly_deployments', 'p25_change_lead_time', 'p50_change_lead_time', 'p75_change_lead_time', 'p25_pipeline_lead_time', 'p50_pipeline_lead_time', 'p75_pipeline_lead_time'],
    'value': [median_weekly_deployments, p25_change_lead_time, p50_change_lead_time, p75_change_lead_time, p25_pipeline_lead_time, p50_pipeline_lead_time, p75_pipeline_lead_time]
}
summary_df = pd.DataFrame(summary_data)

def format_timedelta_summary(td):
    if pd.isnull(td):
        return None
    if isinstance(td, (int, float)):
        return td
    total_seconds = td.total_seconds()
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    return f"{hours:02d}:{minutes:02d}"

summary_df['value'] = summary_df['value'].apply(format_timedelta_summary)

summary_df.to_csv('summary_dora_report.csv', index=False)

print("Report saved to summary_dora_report.csv")
