import pandas as pd
from datetime import datetime, timedelta

df = pd.read_csv('linked_data.csv')

df['change_lead_time'] = df['change_lead_time'].astype(str).str.replace('"', '').str.replace(', ', ' ')
df['pipeline_lead_time'] = df['pipeline_lead_time'].astype(str).str.replace('"', '').str.replace(', ', ' ')
df['time_to_deploy'] = df['time_to_deploy'].astype(str).str.replace('"', '').str.replace(', ', ' ')

def to_timedelta(s):
    return pd.to_timedelta(s, errors='coerce')

df['change_lead_time'] = to_timedelta(df['change_lead_time'])
df['pipeline_lead_time'] = to_timedelta(df['pipeline_lead_time'])
df['time_to_deploy'] = to_timedelta(df['time_to_deploy'])

df['pr_first_commit_at'] = pd.to_datetime(df['pr_first_commit_at'], format='mixed', utc=True)
df['year'] = df['pr_first_commit_at'].dt.isocalendar().year
df['week'] = df['pr_first_commit_at'].dt.isocalendar().week

def p25(x):
    return x.quantile(0.25)

def p50(x):
    return x.quantile(0.5)

def p75(x):
    return x.quantile(0.75)

weekly_report = df.groupby(['year', 'week']).agg(
    total_deployments=('deployment_id', 'count'),
    p25_change_lead_time=('change_lead_time', p25),
    p50_change_lead_time=('change_lead_time', p50),
    p75_change_lead_time=('change_lead_time', p75),
    p25_pipeline_lead_time=('pipeline_lead_time', p25),
    p50_pipeline_lead_time=('pipeline_lead_time', p50),
    p75_pipeline_lead_time=('pipeline_lead_time', p75),
    median_time_to_deploy=('time_to_deploy', 'median')
)

def get_week_display(year, week):
    start_date = datetime.fromisocalendar(year, week, 1)
    end_date = start_date + timedelta(days=6)
    return f"{start_date.strftime('%B %d')}"

weekly_report['week_period'] = [get_week_display(year, week) for year, week in weekly_report.index]

def format_timedelta(td):
    if pd.isnull(td):
        return None
    total_seconds = td.total_seconds()
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    return f"{hours:02d}:{minutes:02d}"

for col in ['p25_change_lead_time', 'p50_change_lead_time', 'p75_change_lead_time', 'p25_pipeline_lead_time', 'p50_pipeline_lead_time', 'p75_pipeline_lead_time', 'median_time_to_deploy']:
    weekly_report[col] = weekly_report[col].apply(format_timedelta)

weekly_report = weekly_report.reset_index(drop=True)[['week_period', 'total_deployments', 'p25_change_lead_time', 'p50_change_lead_time', 'p75_change_lead_time', 'p25_pipeline_lead_time', 'p50_pipeline_lead_time', 'p75_pipeline_lead_time', 'median_time_to_deploy']]

weekly_report.to_csv('weekly_dora_report.csv', index=False)

print("Report saved to weekly_dora_report.csv")