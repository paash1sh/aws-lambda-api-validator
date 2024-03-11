import boto3
import json
import pytest
import os


AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
LAMBDA_FUNCTION = os.getenv("LAMBDA_FUNCTION_NAME", "banking-transaction-processor")


@pytest.fixture(scope="module")
def lambda_client():
    return boto3.client("lambda", region_name=AWS_REGION)


class TestLambdaFunction:

    def test_lambda_function_exists(self, lambda_client):
        response = lambda_client.get_function(FunctionName=LAMBDA_FUNCTION)
        assert response["ResponseMetadata"]["HTTPStatusCode"] == 200
        assert response["Configuration"]["FunctionName"] == LAMBDA_FUNCTION

    def test_lambda_invocation_success(self, lambda_client):
        payload = {
            "account_id": "ACC001",
            "transaction_type": "deposit",
            "amount": 500.00
        }
        response = lambda_client.invoke(
            FunctionName=LAMBDA_FUNCTION,
            InvocationType="RequestResponse",
            Payload=json.dumps(payload)
        )
        assert response["StatusCode"] == 200
        result = json.loads(response["Payload"].read())
        assert result["statusCode"] == 200
        assert "transaction_id" in result["body"]

    def test_lambda_handles_invalid_payload(self, lambda_client):
        payload = {"invalid": "data"}
        response = lambda_client.invoke(
            FunctionName=LAMBDA_FUNCTION,
            InvocationType="RequestResponse",
            Payload=json.dumps(payload)
        )
        result = json.loads(response["Payload"].read())
        assert result["statusCode"] == 400

    def test_lambda_function_timeout_config(self, lambda_client):
        response = lambda_client.get_function_configuration(
            FunctionName=LAMBDA_FUNCTION
        )
        assert response["Timeout"] <= 30, "Lambda timeout should be 30s or less"
        assert response["MemorySize"] >= 128

    def test_lambda_environment_variables_set(self, lambda_client):
        response = lambda_client.get_function_configuration(
            FunctionName=LAMBDA_FUNCTION
        )
        env_vars = response.get("Environment", {}).get("Variables", {})
        assert "DB_HOST" in env_vars
        assert "DB_NAME" in env_vars
# lambda tests
# error tests
# env vars test
