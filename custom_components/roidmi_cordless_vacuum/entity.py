"""Base entity for the Roidmi / Xiaomi cordless vacuum integration."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DEVICE_NAME,
    CONF_MANUFACTURER,
    CONF_MODEL,
    DEFAULT_NAME,
    DOMAIN,
    MANUFACTURER,
    MODEL,
)
from .coordinator import RoidmiCoordinator


class RoidmiEntity(CoordinatorEntity[RoidmiCoordinator]):
    """Base class for all Roidmi entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: RoidmiCoordinator) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        entry_data = coordinator.config_entry.data
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.address)},
            manufacturer=entry_data.get(CONF_MANUFACTURER, MANUFACTURER),
            model=entry_data.get(CONF_MODEL, MODEL),
            name=entry_data.get(CONF_DEVICE_NAME, DEFAULT_NAME),
            sw_version=self._sw_version,
        )

    @property
    def _sw_version(self) -> str | None:
        """Return a firmware description for the device registry."""
        data = self.coordinator.data
        if data is None:
            return None
        parts: list[str] = []
        if data.firmware_version:
            parts.append(f"BLE {data.firmware_version}")
        if data.mcu_version:
            parts.append(f"MCU {data.mcu_version}")
        return " / ".join(parts) if parts else None

    @property
    def stale(self) -> bool:
        """Return True when the displayed values are the last known readings."""
        return self.coordinator.data is not None and not self.coordinator.last_update_success

    @property
    def available(self) -> bool:
        """Keep last known values available after a failed poll."""
        return self.coordinator.data is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Expose whether the readings are stale."""
        return {"stale": self.stale}
