from typing import TYPE_CHECKING

from vaultx.data_migrations.utils import update_data_and_detect_accounts
from vaultx.logging import enter_exit_debug_log
from vaultx.types import (
    SupportedBlockchain,
)

if TYPE_CHECKING:
    from vaultx.data_migrations.progress import MigrationProgressHandler
    from vaultx.vaultx import VaultX


@enter_exit_debug_log()
def data_migration_11(vaultx: 'VaultX', progress_handler: 'MigrationProgressHandler') -> None:
    """
    Introduced at v1.30.0
    """
    # steps are: ethereum accounts + 3 (potentially write to db + updating spam assets and rpc nodes + new round msg)  # noqa: E501
    progress_handler.set_total_steps(len(vaultx.chains_aggregator.accounts.eth) + 3)
    update_data_and_detect_accounts(
        chains=[SupportedBlockchain.ARBITRUM_ONE],
        vaultx=vaultx,
        progress_handler=progress_handler,
    )
