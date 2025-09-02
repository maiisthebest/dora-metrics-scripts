#!/bin/bash

ORG="buildkite-orgname"
PIPELINE="buildkite-pipeline-name"
PER_PAGE=100
OUTPUT_FILE="buildkite_deployments.json"

START_DATE="2023-01-01T00:00:00Z"
END_DATE="2024-07-27T23:08:32.562Z"

set -eo pipefail

if ! command -v jq &>/dev/null; then
    echo "Error: jq is required but not installed." >&2
    exit 1
fi

if [[ -z "$API_TOKEN" ]]; then
    echo "Error: API_TOKEN not set. Export API_TOKEN first." >&2
    exit 1
fi

if [[ ! -f "$OUTPUT_FILE" ]]; then
    echo "[" > "$OUTPUT_FILE" 
    FIRST_PAGE=true
else
    sed -i '' -e '$ s/]$//' "$OUTPUT_FILE"
    FIRST_PAGE=false
fi

PAGE=1

echo "--- Starting export (main branch only, $START_DATE → $END_DATE) ---" >&2

while true; do
    echo "--- Fetching page $PAGE ---" >&2

    RESPONSE=$(curl -s \
      -H "Authorization: Bearer $API_TOKEN" \
      "https://api.buildkite.com/v2/organizations/$ORG/pipelines/$PIPELINE/builds?per_page=$PER_PAGE&page=$PAGE&branch=main&created_from=$START_DATE&created_to=$END_DATE")

    if echo "$RESPONSE" | jq -e 'type == "object" and has("message")' >/dev/null; then
        MESSAGE=$(echo "$RESPONSE" | jq -r '.message')
        echo "--- API error: $MESSAGE ---" >&2
        
    fi

    COUNT=$(echo "$RESPONSE" | jq 'length')
    if [[ "$COUNT" -eq 0 ]]; then
        echo "--- No more builds ---" >&2
        break
    fi

    PAGE_DATA=$(echo "$RESPONSE" | jq '[.[] | {
        id,
        commit,
        branch,
        state,
        pipeline: .pipeline.name,
        created_at, 
        jobs: (.jobs | map({name, state, finished_at}))
    }]')

    if [[ "$FIRST_PAGE" = true ]]; then
        FIRST_PAGE=false
    else
        echo "," >> "$OUTPUT_FILE"
    fi

    echo "$PAGE_DATA" | sed '1s/^\[//' | sed '$s/\]$//' >> "$OUTPUT_FILE"

    ((PAGE++))
done

echo "]" >> "$OUTPUT_FILE"

echo "Export complete: $(jq 'length' "$OUTPUT_FILE") main branch builds saved to $OUTPUT_FILE"
