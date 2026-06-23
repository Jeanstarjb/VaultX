import logging
from typing import TYPE_CHECKING

from vaultx.chain.evm.l2_with_l1_fees.transactions import L2WithL1FeesTransactions
from vaultx.logging import VaultXLogsAdapter

if TYPE_CHECKING:
    from vaultx.chain.optimism.node_inquirer import OptimismInquirer
    from vaultx.db.dbhandler import DBHandler

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class OptimismTransactions(L2WithL1FeesTransactions):

    def __init__(
            self,
            optimism_inquirer: 'OptimismInquirer',
            database: 'DBHandler',
    ) -> None:
        super().__init__(node_inquirer=optimism_inquirer, database=database)
