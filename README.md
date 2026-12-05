# Serverless multi-store catalog

**Request path:** Browser → CloudFront → S3 (`index.html`, JS, CSS, item images)
→ browser JS calls `GET {ApiUrl}/items?store=kyoto` → API Gateway (HTTP API) → Lambda (Python 3.12)
→ DynamoDB **Query** on partition key `storeId = "kyoto"` → JSON back to the page.

## Layout
| Path | What it is |
|---|---|
| `template.yaml` | SAM / CloudFormation: DynamoDB table, HTTP API, Lambda, private S3 bucket, CloudFront (OAC), optional custom domain |
| `backend/app.py` | Lambda handler: validates `?store=`, runs a paginated `Query` (never a `Scan`) |
| `data/stores.json` | Seed data: stores and their items (name, price, rating, image file) |
| `scripts/seed.py` | Uploads images to S3 and writes items to DynamoDB with the image's CloudFront URL |
| `frontend/` | Static site: `index.html`, `app.js`, `styles.css`, `config.js` (generated at deploy), `images/` |
| `.github/workflows/deploy.yml` | CI/CD: on push to `main`, `sam deploy` → seed → sync front end → CloudFront invalidation, using GitHub OIDC to assume an AWS role (`pipeline-role.yaml`), so no AWS keys are stored in GitHub |

## DynamoDB key design
- Partition key `storeId` (e.g. `kyoto`), sort key `itemId` (e.g. `item-001`).
- An item sold at two stores is two rows: `(kyoto, item-001)` and `(osaka, item-001)`.
- One store's page = `Query(KeyConditionExpression = storeId = :s)`, which reads only that partition.

## Bonus items covered
CloudFront in front of S3 · IaC with SAM · CI/CD pipeline (GitHub Actions) · Python Lambda · custom domain (Route 53 + ACM, optional parameters).

## Still to write
Yearly cost estimate for 31,000 stores, as-built diagram, 3–5 production changes, AI prompts + one debugging story.
