import boto3
import pytest
import os
import psycopg2


AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
RDS_INSTANCE = os.getenv("RDS_INSTANCE_ID", "banking-db")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME", "banking")
DB_USER = os.getenv("DB_USER", "qauser")
DB_PASSWORD = os.getenv("DB_PASSWORD")


@pytest.fixture(scope="module")
def rds_client():
    return boto3.client("rds", region_name=AWS_REGION)


@pytest.fixture(scope="module")
def db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    yield conn
    conn.close()


class TestRDSInstance:

    def test_rds_instance_available(self, rds_client):
        response = rds_client.describe_db_instances(
            DBInstanceIdentifier=RDS_INSTANCE
        )
        instance = response["DBInstances"][0]
        assert instance["DBInstanceStatus"] == "available"

    def test_rds_multi_az_enabled(self, rds_client):
        response = rds_client.describe_db_instances(
            DBInstanceIdentifier=RDS_INSTANCE
        )
        instance = response["DBInstances"][0]
        assert instance["MultiAZ"] is True

    def test_database_connection(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        assert result[0] == 1
        cursor.close()

    def test_required_tables_exist(self, db_connection):
        cursor = db_connection.cursor()
        required_tables = ["accounts", "transactions", "users"]
        for table in required_tables:
            cursor.execute(
                "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = %s)",
                (table,)
            )
            exists = cursor.fetchone()[0]
            assert exists, f"Table '{table}' does not exist in database"
        cursor.close()

    def test_transaction_record_integrity(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM transactions WHERE amount <= 0"
        )
        invalid_count = cursor.fetchone()[0]
        assert invalid_count == 0, f"Found {invalid_count} transactions with invalid amounts"
        cursor.close()
# rds validator
# integrity
