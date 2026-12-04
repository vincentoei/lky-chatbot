"""Read provider accounting without generation; never print credentials or key identity."""
import argparse
import datetime
import json
import math
import os
from pathlib import Path

import httpx


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--prior-usage', type=float, default=1.97,
                        help='Conservative usage on earlier project keys, counted once')
    args = parser.parse_args()
    key = os.getenv('OPENROUTER_API_KEY')
    if not key or not math.isfinite(args.prior_usage) or args.prior_usage < 0:
        parser.error('Set OPENROUTER_API_KEY and a finite nonnegative prior usage')
    try:
        with httpx.Client(headers={'Authorization': f'Bearer {key}'}, timeout=15) as client:
            key_response = client.get('https://openrouter.ai/api/v1/key')
            key_response.raise_for_status()
            credit_response = client.get('https://openrouter.ai/api/v1/credits')
            credit_response.raise_for_status()
        data = key_response.json()['data']
        credits = credit_response.json()['data']
        usage = float(data['usage'])
        remaining = float(credits['total_credits']) - float(credits['total_usage'])
        if not all(math.isfinite(value) and value >= 0 for value in (usage, remaining)):
            raise ValueError('Invalid accounting')
        report = {
            'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'key': {field: data.get(field) for field in ('limit', 'limit_remaining', 'limit_reset', 'usage')},
            'prior_project_usage_upper_bound_usd': args.prior_usage,
            'project_spend_upper_bound_usd': args.prior_usage + usage,
            'original_project_allowance_remaining_usd': 10 - args.prior_usage - usage,
            'account_credit_remaining_usd': remaining,
            'scope': 'Metadata-only observation; accounting can lag. Prior usage is owner-reported and conservatively rounded, not reconstructed category receipts.',
            'cost_gate': 'Owner waived original $10 ceiling/$4 reserve as issue #9 delivery gates; existing provider cap retained.',
        }
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise SystemExit('Accounting unavailable; no generation was requested and no provider details were printed.') from None
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
