#!/bin/bash

OWNER="github-ownername"
REPO="github-reponame"
BRANCH="main"
START_DATE="2023-01-01"
END_DATE="2024-12-31"
OUTPUT_FILE="github_pull_requests.csv"

set -eo pipefail

if ! command -v jq &>/dev/null; then
    echo "Error: jq is required but not installed." >&2
    exit 1
fi

if [[ -z "$GITHUB_TOKEN" ]]; then
    echo "Error: GITHUB_TOKEN not set. Export GITHUB_TOKEN first." >&2
    exit 1
fi

echo "pr_id,merged_at,first_commit_at,merge_commit_sha" > "$OUTPUT_FILE"

PAGE=1
PER_PAGE=100

while true; do
  echo "--- Fetching page $PAGE ---" >&2

  RESPONSE=$(curl -s \
    -H "Authorization: token $GITHUB_TOKEN" \
    "https://api.github.com/repos/$OWNER/$REPO/pulls?state=closed&base=$BRANCH&per_page=$PER_PAGE&page=$PAGE")

  if [[ $(echo "$RESPONSE" | jq 'length') -eq 0 ]]; then
    echo "--- No more pages. Exiting. ---" >&2
    break
  fi

  echo "$RESPONSE" | jq -r --arg start "$START_DATE" --arg end "$END_DATE" '
    .[] 
    | select(.merged_at != null) 
    | select(.merged_at >= $start and .merged_at <= $end) 
    | [
        .number,
        .merged_at,
        .created_at,          
        .merge_commit_sha
      ] | @csv
  ' >> "$OUTPUT_FILE"

  ((PAGE++))
done

echo "Fetching pull requests complete." >&2
