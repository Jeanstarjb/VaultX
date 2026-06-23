from typing import Any

from vaultx.db.settings import ModifiableDBSettings
from vaultx.vaultx import VaultX
from vaultx.serialization.serialize import process_result


class SettingsService:
    def __init__(self, vaultx: VaultX) -> None:
        self.vaultx = vaultx

    def set_settings(
            self,
            settings: ModifiableDBSettings,
    ) -> tuple[bool, str, dict[str, Any] | None]:
        success, message = self.vaultx.set_settings(settings)
        if not success:
            return False, message, None

        with self.vaultx.data.db.conn.read_ctx() as cursor:
            new_settings = process_result(self.vaultx.get_settings(cursor))
            cache = self.vaultx.data.db.get_cache_for_api(cursor)
        return True, '', new_settings | cache

    def get_settings(self) -> dict[str, Any]:
        with self.vaultx.data.db.conn.read_ctx() as cursor:
            settings = process_result(self.vaultx.get_settings(cursor))
            cache = self.vaultx.data.db.get_cache_for_api(cursor)
        return settings | cache
