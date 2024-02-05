# aws-lambda-api-validator

Validation scripts for AWS infrastructure used in a banking application. Covers Lambda function invocation, S3 bucket configuration, and RDS PostgreSQL integrity checks. Integrated with GitHub Actions for automated cloud validation on every deployment.

## Tech Stack

- Python 3.11
- boto3 1.26.x
- pytest 7.4.0
- psycopg2
- GitHub Actions
- AWS (Lambda, S3, RDS)

## Test Coverage

| Service | Validations |
|---------|------------|
| Lambda | Exists, invocation, error handling, timeout config, env vars |
| S3 | Bucket exists, versioning, upload/retrieve, public access blocked |
| RDS | Instance available, Multi-AZ, DB connection, table integrity, data integrity |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# fill in AWS credentials and resource names
```

## Running Tests

```bash
# Lambda tests
pytest tests/test_lambda.py -v

# S3 validation
pytest validators/s3_validator.py -v

# RDS validation
pytest validators/rds_validator.py -v

# All
pytest -v
```

## CI/CD

GitHub Actions workflow in `.github/workflows/ci.yml`. AWS credentials stored as GitHub secrets.
# readme
