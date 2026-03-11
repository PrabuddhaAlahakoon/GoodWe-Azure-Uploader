"""GoodWe Azure Uploader integration."""
from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .azure_uploader import AzureCosmosUploader, AzureBlobUploader
from .const import (
    CONF_COSMOS_CONTAINER,
    CONF_COSMOS_DATABASE,
    CONF_COSMOS_ENDPOINT,
    CONF_COSMOS_KEY,
    CONF_SITE_ID,
    CONF_STORAGE_CONNECTION_STRING,
    CONF_STORAGE_CONTAINER,
    CONF_UPLOAD_INTERVAL,
    CONF_UPLOAD_TARGET,
    DEFAULT_UPLOAD_INTERVAL,
    DOMAIN,
    UPLOAD_TARGET_BOTH,
    UPLOAD_TARGET_COSMOS,
    UPLOAD_TARGET_STORAGE,
)
from .coordinator import GoodWeAzureCoordinator

_LOGGER = logging.getLogger(__name__)

type GoodWeAzureConfigEntry = ConfigEntry[GoodWeAzureData]


@dataclass
class GoodWeAzureData:
    """Runtime data for GoodWe Azure integration."""

    coordinator: GoodWeAzureCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: GoodWeAzureConfigEntry) -> bool:
    """Set up GoodWe Azure Uploader from a config entry."""
    data = entry.data
    upload_target = data.get(CONF_UPLOAD_TARGET, UPLOAD_TARGET_COSMOS)

    # Build uploaders based on selected target
    cosmos_uploader: AzureCosmosUploader | None = None
    blob_uploader: AzureBlobUploader | None = None

    if upload_target in (UPLOAD_TARGET_COSMOS, UPLOAD_TARGET_BOTH):
        cosmos_uploader = AzureCosmosUploader(
            endpoint=data[CONF_COSMOS_ENDPOINT],
            key=data[CONF_COSMOS_KEY],
            database=data.get(CONF_COSMOS_DATABASE, "energy"),
            container=data.get(CONF_COSMOS_CONTAINER, "telemetry"),
        )

    if upload_target in (UPLOAD_TARGET_STORAGE, UPLOAD_TARGET_BOTH):
        blob_uploader = AzureBlobUploader(
            connection_string=data[CONF_STORAGE_CONNECTION_STRING],
            container_name=data.get(CONF_STORAGE_CONTAINER, "goodwe-telemetry"),
        )

    coordinator = GoodWeAzureCoordinator(
        hass=hass,
        site_id=data[CONF_SITE_ID],
        upload_interval=data.get(CONF_UPLOAD_INTERVAL, DEFAULT_UPLOAD_INTERVAL),
        upload_target=upload_target,
        cosmos_uploader=cosmos_uploader,
        blob_uploader=blob_uploader,
    )

    # Initial data fetch
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = GoodWeAzureData(coordinator=coordinator)

    _LOGGER.info(
        "GoodWe Azure Uploader started for site '%s' — uploading every %ds to %s",
        data[CONF_SITE_ID],
        data.get(CONF_UPLOAD_INTERVAL, DEFAULT_UPLOAD_INTERVAL),
        upload_target,
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: GoodWeAzureConfigEntry) -> bool:
    """Unload GoodWe Azure Uploader config entry."""
    _LOGGER.info("Unloading GoodWe Azure Uploader for site '%s'", entry.data.get(CONF_SITE_ID))
    return True
