"""Config flow for GoodWe Azure Uploader integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_COSMOS_CONTAINER,
    CONF_COSMOS_DATABASE,
    CONF_COSMOS_ENDPOINT,
    CONF_COSMOS_KEY,
    CONF_GOODWE_ENTITY_PREFIX,
    CONF_SITE_ID,
    CONF_STORAGE_CONNECTION_STRING,
    CONF_STORAGE_CONTAINER,
    CONF_UPLOAD_INTERVAL,
    CONF_UPLOAD_TARGET,
    DEFAULT_COSMOS_CONTAINER,
    DEFAULT_COSMOS_DATABASE,
    DEFAULT_GOODWE_ENTITY_PREFIX,
    DEFAULT_STORAGE_CONTAINER,
    DEFAULT_UPLOAD_INTERVAL,
    DOMAIN,
    UPLOAD_TARGET_BOTH,
    UPLOAD_TARGET_COSMOS,
    UPLOAD_TARGET_STORAGE,
    UPLOAD_TARGETS,
)

_LOGGER = logging.getLogger(__name__)


async def _test_cosmos(hass: HomeAssistant, data: dict[str, Any]) -> bool:
    """Test CosmosDB connectivity in executor."""
    from .azure_uploader import AzureCosmosUploader

    uploader = AzureCosmosUploader(
        endpoint=data[CONF_COSMOS_ENDPOINT],
        key=data[CONF_COSMOS_KEY],
        database=data[CONF_COSMOS_DATABASE],
        container=data[CONF_COSMOS_CONTAINER],
    )
    return await hass.async_add_executor_job(uploader.test_connection)


async def _test_blob(hass: HomeAssistant, data: dict[str, Any]) -> bool:
    """Test Blob Storage connectivity in executor."""
    from .azure_uploader import AzureBlobUploader

    uploader = AzureBlobUploader(
        connection_string=data[CONF_STORAGE_CONNECTION_STRING],
        container_name=data[CONF_STORAGE_CONTAINER],
    )
    return await hass.async_add_executor_job(uploader.test_connection)


class GoodWeAzureConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the GoodWe Azure Uploader config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step 1: Basic configuration."""
        errors: dict[str, str] = {}

        if user_input is not None:
            # Validate connection(s) based on target
            target = user_input[CONF_UPLOAD_TARGET]
            cosmos_ok = True
            blob_ok = True

            if target in (UPLOAD_TARGET_COSMOS, UPLOAD_TARGET_BOTH):
                if not user_input.get(CONF_COSMOS_ENDPOINT):
                    errors[CONF_COSMOS_ENDPOINT] = "cosmos_endpoint_required"
                else:
                    try:
                        cosmos_ok = await _test_cosmos(self.hass, user_input)
                        if not cosmos_ok:
                            errors[CONF_COSMOS_ENDPOINT] = "cosmos_connection_failed"
                    except Exception:  # noqa: BLE001
                        errors[CONF_COSMOS_ENDPOINT] = "cosmos_connection_failed"

            if target in (UPLOAD_TARGET_STORAGE, UPLOAD_TARGET_BOTH):
                if not user_input.get(CONF_STORAGE_CONNECTION_STRING):
                    errors[CONF_STORAGE_CONNECTION_STRING] = "storage_connection_required"
                else:
                    try:
                        blob_ok = await _test_blob(self.hass, user_input)
                        if not blob_ok:
                            errors[CONF_STORAGE_CONNECTION_STRING] = "storage_connection_failed"
                    except Exception:  # noqa: BLE001
                        errors[CONF_STORAGE_CONNECTION_STRING] = "storage_connection_failed"

            if not errors and cosmos_ok and blob_ok:
                return self.async_create_entry(
                    title=f"GoodWe Azure ({user_input[CONF_SITE_ID]})",
                    data=user_input,
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_SITE_ID): str,
                vol.Required(CONF_UPLOAD_TARGET, default=UPLOAD_TARGET_COSMOS): vol.In(UPLOAD_TARGETS),
                vol.Required(CONF_UPLOAD_INTERVAL, default=DEFAULT_UPLOAD_INTERVAL): vol.All(
                    int, vol.Range(min=10, max=3600)
                ),
                # CosmosDB fields (shown always; validated conditionally)
                vol.Optional(CONF_COSMOS_ENDPOINT, default=""): str,
                vol.Optional(CONF_COSMOS_KEY, default=""): str,
                vol.Optional(CONF_COSMOS_DATABASE, default=DEFAULT_COSMOS_DATABASE): str,
                vol.Optional(CONF_COSMOS_CONTAINER, default=DEFAULT_COSMOS_CONTAINER): str,
                # Blob Storage fields
                vol.Optional(CONF_STORAGE_CONNECTION_STRING, default=""): str,
                vol.Optional(CONF_STORAGE_CONTAINER, default=DEFAULT_STORAGE_CONTAINER): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
