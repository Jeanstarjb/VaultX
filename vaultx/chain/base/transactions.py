import logging
from typing import TYPE_CHECKING

from vaultx.chain.evm.l2_with_l1_fees.transactions import L2WithL1FeesTransactions
from vaultx.logging import VaultXLogsAdapter

if TYPE_CHECKING:
    from vaultx.chain.base.node_inquirer import BaseInquirer
    from vaultx.db.dbhandler import DBHandler

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class BaseTransactions(L2WithL1FeesTransactions):

    def __init__(
            self,
            base_inquirer: 'BaseInquirer',
            database: 'DBHandler',
    ) -> None:
        super().__init__(node_inquirer=base_inquirer, database=database)
