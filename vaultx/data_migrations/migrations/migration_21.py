from typing import TYPE_CHECKING

from vaultx.data_migrations.common import migrate_addressbook_none_to_ecosystem_key
from vaultx.logging import enter_exit_debug_log
from vaultx.utils.progress import perform_userdb_migration_steps, progress_step

if TYPE_CHECKING:
    from vaultx.data_migrations.progress import MigrationProgressHandler
    from vaultx.vaultx import VaultX


@enter_exit_debug_log()
def data_migration_21(vaultx: 'VaultX', progress_handler: 'MigrationProgressHandler') -> None:
    """Introduced at v1.40.1
    Replace 'NONE' blockchain marker in user address_book with ecosystem-specific key.
    """

    @progress_step(description='Upgrading address book ecosystem names')
    def _migrate_ecosystem_names(vaultx: 'VaultX') -> None:
        migrate_addressbook_none_to_ecosystem_key(
            connection=vaultx.data.db.conn,
            msg_aggregator=vaultx.msg_aggregator,
        )

    perform_userdb_migration_steps(vaultx, progress_handler, should_vacuum=True)
