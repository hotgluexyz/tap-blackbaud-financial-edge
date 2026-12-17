# tap-blackbaud-financial-edge

A [Singer](https://www.singer.io/) tap for **Blackbaud Financial Edge NXT**, built with [hotglue-singer-sdk](https://github.com/hotgluexyz/HotglueSingerSDK). It reads General Ledger reference data through the [SKY API](https://developer.blackbaud.com/skyapi/products/fenxt): the chart of accounts, projects, transaction codes and journal entry batches. Hotglue uses these to fill mapping dropdowns and to validate accounts before writing journal entries with `target-blackbaud-financial-edge`.

This connector is separate from `tap-blackbaud`, which reads Raiser's Edge NXT. The two share only SKY OAuth and the subscription key header.

## Streams

| Stream | Endpoint (`/generalledger/v1`) | Primary key | Replication |
| ------ | ------------------------------ | ----------- | ----------- |
| `accounts` | `GET /accounts` | `account_id` | incremental on `date_modified` |
| `projects` | `GET /projects` | `project_id` | incremental on `date_modified` |
| `transaction_codes` | `GET /transactioncodes` | `transaction_code_id` | full table |
| `transaction_code_values` | `GET /transactioncodes/{id}/values` (child of `transaction_codes`) | `transaction_code_id`, `id` | full table |
| `journal_entry_batches` | `GET /journalentrybatches` | `batch_id` | incremental on `date_modified` |

Collections return `{"count": N, "value": [...]}` and page with `limit`/`offset`; `next_link` is always null, so the tap pages until it has read `count` records. Incremental streams send the bookmark (or `start_date`) as `last_modified`. Transaction codes and their values are plain, unpaged lists.

`journal_entry_batches` emits batch headers only. Batch detail (`GET /journalentrybatches/{id}`) holds the journal entry lines; read it per batch when needed.

Requests retry 429 and 5xx responses up to five times, honouring `Retry-After`.

## Configuration

| Setting | Required | Default | Description |
| ------- | -------- | ------- | ----------- |
| `subscription_key` | yes | | SKY API subscription key (`Bb-Api-Subscription-Key`). Sensitive. |
| `client_id` | yes* | | SKY application ID. |
| `client_secret` | yes* | | SKY application secret. Sensitive. |
| `refresh_token` | yes* | | OAuth refresh token for the connected environment. Sensitive. |
| `redirect_uri` | no | | OAuth redirect URI from the connect flow. Not used by token refresh. |
| `access_token` | no | | Current access token, used until `expires_in`. Sensitive. |
| `expires_in` | no | | Access token expiry as a Unix timestamp. |
| `_refresh_token_via_hg_api` | no | `true` | Refresh through Hotglue's access-token API. Set `false` for standalone runs. |
| `start_date` | no | | Earliest `date_modified` for incremental streams. |
| `page_size` | no | `500` | Records per request, 1 to 5000. |

\* Needed for local token refresh. On Hotglue the access token can come from the platform instead.

When you connect, choose the environment that holds Financial Edge. In the SKY Developer Cohort sandbox that is **SKY Developer Cohort Environment 1**; the default "Integration SKY Developer Cohort" environment returns 403 on the General Ledger API.

### Example `config.json`

```json
{
  "subscription_key": "YOUR_SUBSCRIPTION_KEY",
  "client_id": "YOUR_CLIENT_ID",
  "client_secret": "YOUR_CLIENT_SECRET",
  "refresh_token": "YOUR_REFRESH_TOKEN",
  "_refresh_token_via_hg_api": false,
  "start_date": "2000-01-01T00:00:00Z"
}
```

Keep credentials, catalogs and Singer output in the git-ignored `.secrets/` directory.

## Usage

```bash
uv venv --python 3.10 --seed .venv
uv pip install --python .venv/bin/python -e .
mkdir -p .secrets && cd .secrets
../.venv/bin/tap-blackbaud-financial-edge --config config.json --discover > catalog.json
# Select streams interactively (or set "selected": true in each stream's root metadata)
../.venv/bin/pip install https://github.com/hotgluexyz/singer-discover/archive/master.zip
../.venv/bin/singer-discover --input catalog.json --output catalog-selected.json
../.venv/bin/tap-blackbaud-financial-edge --config config.json --catalog catalog-selected.json > data.singer
```

## Tests

```bash
uv pip install --python .venv/bin/python pytest
.venv/bin/pytest
```
