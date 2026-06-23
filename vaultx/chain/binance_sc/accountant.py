from typing import TYPE_CHECKING

from vaultx.chain.evm.accounting.aggregator import EVMAccountingAggregator

if TYPE_CHECKING:
    from vaultx.user_messages import MessagesAggregator

    from .node_inquirer import BinanceSCInquirer


class BinanceSCAccountingAggregator(EVMAccountingAggregator):

    def __init__(
            self,
            node_inquirer: 'BinanceSCInquirer',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            node_inquirer=node_inquirer,
            msg_aggregator=msg_aggregator,
            modules_path='vaultx.chain.binance_sc.modules',
        )
