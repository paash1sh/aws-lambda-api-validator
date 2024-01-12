import boto3
import pytest
import os


AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET_NAME", "banking-app-storage")


@pytest.fixture(scope="module")
def s3_client():
    return boto3.client("s3", region_name=AWS_REGION)


class TestS3Storage:

    def test_bucket_exists(self, s3_client):
        response = s3_client.head_bucket(Bucket=S3_BUCKET)
        assert response["ResponseMetadata"]["HTTPStatusCode"] == 200

    def test_bucket_versioning_enabled(self, s3_client):
        response = s3_client.get_bucket_versioning(Bucket=S3_BUCKET)
        assert response.get("Status") == "Enabled"

    def test_upload_and_retrieve_file(self, s3_client):
        key = "test/qa-test-file.txt"
        content = b"QA test file content"
        s3_client.put_object(Bucket=S3_BUCKET, Key=key, Body=content)
        response = s3_client.get_object(Bucket=S3_BUCKET, Key=key)
        retrieved = response["Body"].read()
        assert retrieved == content
        # cleanup
        s3_client.delete_object(Bucket=S3_BUCKET, Key=key)

    def test_bucket_not_publicly_accessible(self, s3_client):
        response = s3_client.get_public_access_block(Bucket=S3_BUCKET)
        config = response["PublicAccessBlockConfiguration"]
        assert config["BlockPublicAcls"] is True
        assert config["BlockPublicPolicy"] is True

    def test_file_listing(self, s3_client):
        response = s3_client.list_objects_v2(Bucket=S3_BUCKET, MaxKeys=10)
        assert response["ResponseMetadata"]["HTTPStatusCode"] == 200
        assert "Contents" in response or response["KeyCount"] == 0
# s3 validator
# fix
