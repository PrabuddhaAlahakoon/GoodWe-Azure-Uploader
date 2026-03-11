"""Azure uploader for GoodWe telemetry data."""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

_LOGGER = logging.getLogger(__name__)

class AzureCosmosUploader:
    """Upload telemetry to Azure CosmosDB."""

    def __init__(self, endpoint: str, key: str, database: str, container: str) -> None:
        """Initialize the CosmosDB uploader."""
        self._endpoint = endpoint
        self._key = key
        self._database = database
        self._container = container
        self._client = None
        self._container_client = None

    def connect(self) -> None:
        """Establish CosmosDB connection."""
        from azure.cosmos import CosmosClient, PartitionKey, exceptions

        self._client = CosmosClient(self._endpoint, credential=self._key)

        # Create database if it doesn't exist
        try:
            db = self._client.create_database_if_not_exists(id=self._database)
        except exceptions.CosmosResourceExistsError:
            db = self._client.get_database_client(self._database)

        # Create container if it doesn't exist, partitioned by device_id
        try:
            self._container_client = db.create_container_if_not_exists(
                id=self._container,
                partition_key=PartitionKey(path="/device_id"),
                default_ttl=60 * 60 * 24 * 90,  # 90-day TTL on raw telemetry
            )
        except exceptions.CosmosResourceExistsError:
            self._container_client = db.get_container_client(self._container)

        _LOGGER.info("Connected to CosmosDB: %s / %s", self._database, self._container)

    def upload(self, telemetry: dict[str, Any]) -> bool:
        """Upload a telemetry document."""
        if self._container_client is None:
            _LOGGER.error("CosmosDB client not connected")
            return False

        try:
            doc = {
                "id": str(uuid4()),
                **telemetry,
            }
            self._container_client.upsert_item(doc)
            _LOGGER.debug("Uploaded telemetry to CosmosDB: device=%s", telemetry.get("device_id"))
            return True
        except Exception as err:  # noqa: BLE001
            _LOGGER.error("Failed to upload to CosmosDB: %s", err)
            return False

    def test_connection(self) -> bool:
        """Test CosmosDB connectivity."""
        try:
            self.connect()
            return True
        except Exception as err:  # noqa: BLE001
            _LOGGER.error("CosmosDB connection test failed: %s", err)
            return False

class AzureBlobUploader:
    """Upload telemetry to Azure Blob Storage as JSON lines."""

    def __init__(self, connection_string: str, container_name: str) -> None:
        """Initialize the Blob Storage uploader."""
        self._connection_string = connection_string
        self._container_name = container_name
        self._client = None
        self._container_client = None

    def connect(self) -> None:
        """Establish Blob Storage connection."""
        from azure.storage.blob import BlobServiceClient

        self._client = BlobServiceClient.from_connection_string(self._connection_string)

        # Ensure container exists
        self._container_client = self._client.get_container_client(self._container_name)
        try:
            self._container_client.create_container()
        except Exception:  # noqa: BLE001
            pass  # Container already exists

        _LOGGER.info("Connected to Azure Blob Storage: %s", self._container_name)

    def upload(self, telemetry: dict[str, Any]) -> bool:
        """Append telemetry as a JSON line to a daily blob."""
        if self._container_client is None:
            _LOGGER.error("Blob Storage client not connected")
            return False

        try:
            device_id = telemetry.get("device_id", "unknown")
            date_str = datetime.now(timezone.utc).strftime("%Y/%m/%d")
            blob_name = f"{device_id}/{date_str}/telemetry.jsonl"

            line = json.dumps(telemetry) + "\n"
            blob_client = self._container_client.get_blob_client(blob_name)

            # Append to blob (create if not exists)
            try:
                blob_client.upload_blob(line, overwrite=False)
            except Exception:  # noqa: BLE001
                # Blob exists — append by downloading, appending, re-uploading
                # For high-volume use, consider Append Blobs instead
                existing = blob_client.download_blob().readall().decode("utf-8")
                blob_client.upload_blob(existing + line, overwrite=True)

            _LOGGER.debug("Uploaded telemetry to Blob Storage: %s", blob_name)
            return True
        except Exception as err:  # noqa: BLE001
            _LOGGER.error("Failed to upload to Blob Storage: %s", err)
            return False

    def test_connection(self) -> bool:
        """Test Blob Storage connectivity."""
        try:
            self.connect()
            return True
        except Exception as err:  # noqa: BLE001
            _LOGGER.error("Blob Storage connection test failed: %s", err)
            return False
