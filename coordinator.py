"""GoodWe Azure coordinator — reads GoodWe HA entities and pushes telemetry to Azure."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .azure_uploader import AzureCosmosUploader, AzureBlobUploader
from .const import (
    DOMAIN,
    GOODWE_SENSORS,
    UPLOAD_TARGET_BOTH,
    UPLOAD_TARGET_COSMOS,
    UPLOAD_TARGET_STORAGE,
)

_LOGGER = logging.getLogger(__name__)


class GoodWeAzureCoordinator(DataUpdateCoordinator):
    """Coordinator that reads GoodWe sensor states and uploads to Azure."""

    def __init__(
        self,
        hass: HomeAssistant,
        site_id: str,
        upload_interval: int,
        upload_target: str,
        cosmos_uploader: AzureCosmosUploader | None = None,
        blob_uploader: AzureBlobUploader | None = None,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=upload_interval),
        )
        self.site_id = site_id
        self.upload_target = upload_target
        self.cosmos_uploader = cosmos_uploader
        self.blob_uploader = blob_uploader

        # Connect uploaders
        if cosmos_uploader and upload_target in (UPLOAD_TARGET_COSMOS, UPLOAD_TARGET_BOTH):
            cosmos_uploader.connect()
        if blob_uploader and upload_target in (UPLOAD_TARGET_STORAGE, UPLOAD_TARGET_BOTH):
            blob_uploader.connect()

    def _read_goodwe_sensors(self) -> dict[str, Any]:
        """Read all GoodWe sensor states from HA state machine.
        GOODWE_SENSORS keys are full entity IDs e.g. 'sensor.pv_power'
        """
        readings: dict[str, Any] = {}
        missing: list[str] = []

        for entity_id, meta in GOODWE_SENSORS.items():
            state = self.hass.states.get(entity_id)

            if state is None:
                missing.append(entity_id)
                continue

            raw = state.state
            if raw in ("unknown", "unavailable", None):
                readings[entity_id] = None
                continue

            # Try numeric cast; keep as string for enums like work_mode
            try:
                readings[entity_id] = float(raw)
            except (ValueError, TypeError):
                readings[entity_id] = raw

        if missing:
            _LOGGER.debug("GoodWe entities not found (may be normal): %s", missing)

        return readings

    def _build_telemetry_document(self, sensor_data: dict[str, Any]) -> dict[str, Any]:
        """Build the telemetry document to push to Azure."""
        now = datetime.now(timezone.utc)

        def get(entity_id: str) -> Any:
            return sensor_data.get(entity_id)

        return {
            # Identity & partitioning
            "id":                   f"{self.site_id}_{int(now.timestamp())}",
            "device_id":            self.site_id,
            "site_id":              self.site_id,
            "source":               "goodwe",
            "model":                "GW10KT-DT",
            # Timestamps
            "timestamp":            now.isoformat(),
            "timestamp_epoch":      int(now.timestamp()),
            "date":                 now.strftime("%Y-%m-%d"),
            "hour":                 now.hour,
            # PV Input
            "pv_power_w":           get("sensor.pv_power"),
            "pv1_voltage_v":        get("sensor.pv1_voltage"),
            "pv1_current_a":        get("sensor.pv1_current"),
            "pv1_power_w":          get("sensor.pv1_power"),
            "pv2_voltage_v":        get("sensor.pv2_voltage"),
            "pv2_current_a":        get("sensor.pv2_current"),
            "pv2_power_w":          get("sensor.pv2_power"),
            # Energy
            "today_pv_kwh":         get("sensor.todays_pv_generation"),
            "total_pv_kwh":         get("sensor.total_pv_generation"),
            # Grid output
            "total_power_w":        get("sensor.total_power"),
            "power_factor":         get("sensor.power_factor"),
            # Grid — Phase L1
            "l1_voltage_v":         get("sensor.on_grid_l1_voltage"),
            "l1_current_a":         get("sensor.on_grid_l1_current"),
            "l1_frequency_hz":      get("sensor.on_grid_l1_frequency"),
            "l1_power_w":           get("sensor.on_grid_l1_power"),
            # Grid — Phase L2
            "l2_voltage_v":         get("sensor.on_grid_l2_voltage"),
            "l2_current_a":         get("sensor.on_grid_l2_current"),
            "l2_frequency_hz":      get("sensor.on_grid_l2_frequency"),
            "l2_power_w":           get("sensor.on_grid_l2_power"),
            # Grid — Phase L3
            "l3_voltage_v":         get("sensor.on_grid_l3_voltage"),
            "l3_current_a":         get("sensor.on_grid_l3_current"),
            "l3_frequency_hz":      get("sensor.on_grid_l3_frequency"),
            "l3_power_w":           get("sensor.on_grid_l3_power"),
            # Grid — Line voltages
            "l1_l2_voltage_v":      get("sensor.on_grid_l1_l2_voltage"),
            "l2_l3_voltage_v":      get("sensor.on_grid_l2_l3_voltage"),
            "l3_l1_voltage_v":      get("sensor.on_grid_l3_l1_voltage"),
            # Inverter
            "inverter_temp_c":      get("sensor.inverter_temperature"),
            "bus_voltage_v":        get("sensor.bus_voltage"),
            "nbus_voltage_v":       get("sensor.nbus_voltage"),
            "work_mode":            get("sensor.work_mode"),
            "work_mode_code":       get("sensor.work_mode_code"),
            "safety_country":       get("sensor.safety_country"),
            "safety_country_code":  get("sensor.safety_country_code"),
            # Diagnostics
            "error_codes":          get("sensor.error_codes"),
            "warning_code":         get("sensor.warning_code"),
            "derating_mode":        get("sensor.derating_mode"),
            "derating_mode_code":   get("sensor.derating_mode_code"),
            "funbit":               get("sensor.funbit"),
            "inverter_timestamp":   get("sensor.timestamp"),
            # Full raw dump
            "raw":                  sensor_data,
        }

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from GoodWe entities and push to Azure."""
        try:
            sensor_data = await self.hass.async_add_executor_job(self._read_goodwe_sensors)
            telemetry = self._build_telemetry_document(sensor_data)

            success = await self.hass.async_add_executor_job(self._upload, telemetry)
            if not success:
                _LOGGER.warning("One or more Azure uploads failed this cycle")

            return telemetry

        except Exception as err:
            raise UpdateFailed(f"GoodWe Azure update failed: {err}") from err

    def _upload(self, telemetry: dict[str, Any]) -> bool:
        """Synchronous upload to Azure (runs in executor)."""
        results = []

        if self.cosmos_uploader and self.upload_target in (UPLOAD_TARGET_COSMOS, UPLOAD_TARGET_BOTH):
            results.append(self.cosmos_uploader.upload(telemetry))

        if self.blob_uploader and self.upload_target in (UPLOAD_TARGET_STORAGE, UPLOAD_TARGET_BOTH):
            results.append(self.blob_uploader.upload(telemetry))

        return all(results) if results else False
