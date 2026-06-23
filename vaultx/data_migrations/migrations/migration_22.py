import logging
from typing import TYPE_CHECKING

from vaultx.exchanges.coinbase import ECDSA_KEY_RE
from vaultx.logging import VaultXLogsAdapter, enter_exit_debug_log
from vaultx.types import Location
from vaultx.utils.progress import perform_userdb_migration_steps, progress_step

if TYPE_CHECKING:
    from vaultx.data_migrations.progress import MigrationProgressHandler
    from vaultx.vaultx import VaultX

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


@enter_exit_debug_log()
def data_migration_22(vaultx: 'VaultX', progress_handler: 'MigrationProgressHandler') -> None:
    """Introduced at v1.41.3
    - Removes any Coinbase exchanges with legacy api keys.
    - Purges eth validators cache to recalculate exiting accumulating validators rewards.
    """
    @progress_step(description='Removing legacy Coinbase api keys')
    def _remove_legacy_coinbase_keys(vaultx: 'VaultX') -> None:
        with vaultx.data.db.conn.read_ctx() as cursor:
            creds = vaultx.data.db.get_exchange_credentials(
                cursor=cursor,
                location=Location.COINBASE,
            )[Location.COINBASE]

        success = True
        for cred in creds:
            if (
                ECDSA_KEY_RE.match(cred.api_key) or
                (len(cred.api_key) == 36 and cred.api_key.count('-') == 4)
            ):  # skip any valid ECDSA or ED25519 keys
                continue

            # Use delete_exchange to remove both from the DB and the list of connected exchanges.
            success, msg = vaultx.exchange_manager.delete_exchange(
                name=cred.name,
                location=cred.location,
            )
            if not success:
                log.error(f'Failed to remove legacy coinbase credentials for {cred.name}: {msg}')

        if not success:
            vaultx.msg_aggregator.add_error('Failed to remove legacy coinbase credentials. See logs for details.')  # noqa: E501

    @progress_step(description='Purging eth validators data cache')
    def _purge_eth_validators_data_cache(vaultx: 'VaultX') -> None:
        """Purge cached data for accumulating validators to fix double-counted exit rewards.
        See https://github.com/vaultx/vaultx/issues/11146
        """
        with vaultx.data.db.conn.write_ctx() as write_cursor:
            write_cursor.execute(
                'DELETE FROM eth_validators_data_cache WHERE validator_index IN '
                '(SELECT validator_index FROM eth2_validators WHERE validator_type = 2)',
            )

    perform_userdb_migration_steps(vaultx, progress_handler, should_vacuum=False)
