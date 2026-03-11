"""Constants for GoodWe Azure Uploader integration."""

DOMAIN = "goodwe_azure"

# Config entry keys
CONF_COSMOS_ENDPOINT = "cosmos_endpoint"
CONF_COSMOS_KEY = "cosmos_key"
CONF_COSMOS_DATABASE = "cosmos_database"
CONF_COSMOS_CONTAINER = "cosmos_container"
CONF_STORAGE_CONNECTION_STRING = "storage_connection_string"
CONF_STORAGE_CONTAINER = "storage_container"
CONF_UPLOAD_TARGET = "upload_target"
CONF_UPLOAD_INTERVAL = "upload_interval"
CONF_GOODWE_ENTITY_PREFIX = "goodwe_entity_prefix"
CONF_SITE_ID = "site_id"

# Upload targets
UPLOAD_TARGET_COSMOS = "cosmosdb"
UPLOAD_TARGET_STORAGE = "blob_storage"
UPLOAD_TARGET_BOTH = "both"

UPLOAD_TARGETS = [UPLOAD_TARGET_COSMOS, UPLOAD_TARGET_STORAGE, UPLOAD_TARGET_BOTH]

# Defaults
DEFAULT_COSMOS_DATABASE = "energy"
DEFAULT_COSMOS_CONTAINER = "telemetry"
DEFAULT_STORAGE_CONTAINER = "goodwe-telemetry"
DEFAULT_UPLOAD_INTERVAL = 60  # seconds

# GoodWe GW10KT-DT entity IDs — exact HA entity IDs (no prefix needed)
# Derived from actual device entities: 3-phase, dual MPPT, no battery
GOODWE_SENSORS = {
    # PV Input
    "sensor.pv_power":              {"name": "PV Power",            "unit": "W",   "category": "pv"},
    "sensor.pv1_voltage":           {"name": "PV1 Voltage",         "unit": "V",   "category": "pv"},
    "sensor.pv1_current":           {"name": "PV1 Current",         "unit": "A",   "category": "pv"},
    "sensor.pv1_power":             {"name": "PV1 Power",           "unit": "W",   "category": "pv"},
    "sensor.pv2_voltage":           {"name": "PV2 Voltage",         "unit": "V",   "category": "pv"},
    "sensor.pv2_current":           {"name": "PV2 Current",         "unit": "A",   "category": "pv"},
    "sensor.pv2_power":             {"name": "PV2 Power",           "unit": "W",   "category": "pv"},
    # Energy
    "sensor.todays_pv_generation":  {"name": "Today's PV Generation","unit": "kWh", "category": "energy"},
    "sensor.total_pv_generation":   {"name": "Total PV Generation", "unit": "kWh", "category": "energy"},
    # Grid — Phase L1
    "sensor.on_grid_l1_voltage":    {"name": "L1 Voltage",          "unit": "V",   "category": "grid"},
    "sensor.on_grid_l1_current":    {"name": "L1 Current",          "unit": "A",   "category": "grid"},
    "sensor.on_grid_l1_frequency":  {"name": "L1 Frequency",        "unit": "Hz",  "category": "grid"},
    "sensor.on_grid_l1_power":      {"name": "L1 Power",            "unit": "W",   "category": "grid"},
    # Grid — Phase L2
    "sensor.on_grid_l2_voltage":    {"name": "L2 Voltage",          "unit": "V",   "category": "grid"},
    "sensor.on_grid_l2_current":    {"name": "L2 Current",          "unit": "A",   "category": "grid"},
    "sensor.on_grid_l2_frequency":  {"name": "L2 Frequency",        "unit": "Hz",  "category": "grid"},
    "sensor.on_grid_l2_power":      {"name": "L2 Power",            "unit": "W",   "category": "grid"},
    # Grid — Phase L3
    "sensor.on_grid_l3_voltage":    {"name": "L3 Voltage",          "unit": "V",   "category": "grid"},
    "sensor.on_grid_l3_current":    {"name": "L3 Current",          "unit": "A",   "category": "grid"},
    "sensor.on_grid_l3_frequency":  {"name": "L3 Frequency",        "unit": "Hz",  "category": "grid"},
    "sensor.on_grid_l3_power":      {"name": "L3 Power",            "unit": "W",   "category": "grid"},
    # Grid — Line Voltages
    "sensor.on_grid_l1_l2_voltage": {"name": "L1-L2 Voltage",       "unit": "V",   "category": "grid"},
    "sensor.on_grid_l2_l3_voltage": {"name": "L2-L3 Voltage",       "unit": "V",   "category": "grid"},
    "sensor.on_grid_l3_l1_voltage": {"name": "L3-L1 Voltage",       "unit": "V",   "category": "grid"},
    # Grid — Summary
    "sensor.total_power":           {"name": "Total Power",         "unit": "W",   "category": "grid"},
    "sensor.power_factor":          {"name": "Power Factor",        "unit": None,  "category": "grid"},
    # Inverter
    "sensor.inverter_temperature":  {"name": "Inverter Temperature","unit": "°C",  "category": "inverter"},
    "sensor.bus_voltage":           {"name": "Bus Voltage",         "unit": "V",   "category": "inverter"},
    "sensor.nbus_voltage":          {"name": "NBus Voltage",        "unit": "V",   "category": "inverter"},
    "sensor.work_mode":             {"name": "Work Mode",           "unit": None,  "category": "inverter"},
    "sensor.work_mode_code":        {"name": "Work Mode Code",      "unit": None,  "category": "inverter"},
    "sensor.safety_country":        {"name": "Safety Country",      "unit": None,  "category": "inverter"},
    "sensor.safety_country_code":   {"name": "Safety Country Code", "unit": None,  "category": "inverter"},
    # Diagnostics
    "sensor.error_codes":           {"name": "Error Codes",         "unit": None,  "category": "diagnostic"},
    "sensor.warning_code":          {"name": "Warning Code",        "unit": None,  "category": "diagnostic"},
    "sensor.derating_mode":         {"name": "Derating Mode",       "unit": None,  "category": "diagnostic"},
    "sensor.derating_mode_code":    {"name": "Derating Mode Code",  "unit": None,  "category": "diagnostic"},
    "sensor.funbit":                {"name": "FunBit",              "unit": None,  "category": "diagnostic"},
    "sensor.timestamp":             {"name": "Inverter Timestamp",  "unit": None,  "category": "diagnostic"},
}
