#!/usr/bin/env bash
# clear-mastodon-posts.sh
#
# Deletes all statuses posted by the bot accounts on the humanitarian.observer
# testing instance. Uses the Mastodon REST API (no SSH required).
#
# USAGE
#   export PRESS_TOKEN="<access token of the @press bot account>"
#   export NEWS_TOKEN="<access token of the @news bot account>"
#   bash scripts/clear-mastodon-posts.sh
#
# Tokens come from each bot account: Preferences → Development → your application.
#
# WHAT IT DOES
#   1. Fetches all statuses for each account (paginated, 40 at a time).
#   2. DELETEs each status individually via DELETE /api/v1/statuses/:id.
#
# The server-side alternative (fastest, requires SSH to the node hosting social_web):
#
#   ssh <user>@<swarm-node> 'sudo docker exec $(sudo docker ps -q -f name=social_web) bash -c "
#     export SECRET_KEY_BASE=\$(cat /run/secrets/MASTODON_SECRET_KEY_BASE)
#     export OTP_SECRET=\$(cat /run/secrets/MASTODON_OTP_SECRET)
#     export DB_PASS=\$(cat /run/secrets/MASTODON_DB_PASSWORD)
#     export ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY=\$(cat /run/secrets/MASTODON_AR_PRIMARY_KEY)
#     export ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY=\$(cat /run/secrets/MASTODON_AR_DETERMINISTIC_KEY)
#     export ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT=\$(cat /run/secrets/MASTODON_AR_KEY_DERIVATION_SALT)
#     export VAPID_PRIVATE_KEY=\$(cat /run/secrets/MASTODON_VAPID_PRIVATE_KEY)
#     export VAPID_PUBLIC_KEY=\$(cat /run/secrets/MASTODON_VAPID_PUBLIC_KEY)
#     RAILS_ENV=production bundle exec rails runner \"count = Status.where(account: Account.local).count; Status.where(account: Account.local).destroy_all; puts \\\"Deleted #{count} statuses.\\\"\"
#   "'
#
# Note: Swarm secrets are mounted under
# /run/secrets/ but NOT auto-exported into exec sessions — they must be exported
# explicitly as shown above, or Rails will refuse to boot.

set -euo pipefail

INSTANCE="https://humanitarian.observer"

# ── helpers ────────────────────────────────────────────────────────────────────

delete_all_statuses() {
  local label="$1"
  local token="$2"
  local total=0

  echo "==> [$label] Fetching account info..."
  local account_id
  account_id=$(curl -sf \
    -H "Authorization: Bearer ${token}" \
    "${INSTANCE}/api/v1/accounts/verify_credentials" \
    | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

  echo "    account_id=${account_id}"

  while true; do
    # Fetch next page (oldest first so max_id never cycles)
    local page
    page=$(curl -sf \
      -H "Authorization: Bearer ${token}" \
      "${INSTANCE}/api/v1/accounts/${account_id}/statuses?limit=40&exclude_reblogs=false")

    local count
    count=$(echo "$page" | python3 -c "import sys,json; print(len(json.load(sys.stdin)))")

    if [[ "$count" -eq 0 ]]; then
      echo "    No more statuses."
      break
    fi

    echo "    Deleting ${count} statuses..."

    # Extract IDs and delete each one
    echo "$page" | python3 -c "
import sys, json
for s in json.load(sys.stdin):
    print(s['id'])
" | while read -r status_id; do
      curl -sf -X DELETE \
        -H "Authorization: Bearer ${token}" \
        "${INSTANCE}/api/v1/statuses/${status_id}" > /dev/null
      echo -n "."
    done

    echo ""
    total=$((total + count))

    # Mastodon rate-limit: ~300 req / 5 min; pause briefly between pages
    sleep 1
  done

  echo "==> [$label] Done. Deleted ${total} statuses total."
}

# ── main ───────────────────────────────────────────────────────────────────────

if [[ -z "${PRESS_TOKEN:-}" && -z "${NEWS_TOKEN:-}" ]]; then
  echo "ERROR: Set at least one of PRESS_TOKEN or NEWS_TOKEN before running."
  echo "  export PRESS_TOKEN='<token>'"
  echo "  export NEWS_TOKEN='<token>'"
  exit 1
fi

[[ -n "${PRESS_TOKEN:-}" ]] && delete_all_statuses "@press" "$PRESS_TOKEN"
[[ -n "${NEWS_TOKEN:-}" ]]  && delete_all_statuses "@news"  "$NEWS_TOKEN"

echo ""
echo "All done."
