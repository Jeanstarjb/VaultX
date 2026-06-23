import logging
from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
from vaultx.chain.evm.l2_with_l1_fees.decoding.decoder import L2WithL1FeesTransactionDecoder
from vaultx.constants.assets import A_ETH
from vaultx.db.l2withl1feestx import DBL2WithL1FeesTx
from vaultx.logging import VaultXLogsAdapter
from vaultx.types import ChecksumEvmAddress

if TYPE_CHECKING:
    from vaultx.chain.base.node_inquirer import BaseInquirer
    from vaultx.chain.base.transactions import BaseTransactions
    from vaultx.db.dbhandler import DBHandler
    from vaultx.externalapis.monerium import Monerium
    from vaultx.premium.premium import Premium

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class BaseTransactionDecoder(L2WithL1FeesTransactionDecoder):

    def __init__(
            self,
            database: 'DBHandler',
            base_inquirer: 'BaseInquirer',
            transactions: 'BaseTransactions',
            premium: 'Premium | None' = None,
            monerium: 'Monerium | None' = None,
    ):
        super().__init__(
            database=database,
            node_inquirer=base_inquirer,
            transactions=transactions,
            value_asset=A_ETH.resolve_to_asset_with_oracles(),
            event_rules=[],
            misc_counterparties=[],
            base_tools=BaseEvmDecoderTools(
                database=database,
                evm_inquirer=base_inquirer,
                is_non_conformant_erc721_fn=self._is_non_conformant_erc721,
                address_is_exchange_fn=self._address_is_exchange,
            ),
            premium=premium,
            dbevmtx_class=DBL2WithL1FeesTx,
            monerium=monerium,
        )
        self.evm_inquirer: BaseInquirer  # re-affirm type

    # -- methods that need to be implemented by child classes --

    @staticmethod
    def _is_non_conformant_erc721(address: ChecksumEvmAddress) -> bool:  # pylint: disable=unused-argument
        return False

    @staticmethod
    def _address_is_exchange(address: ChecksumEvmAddress) -> str | None:  # pylint: disable=unused-argument
        return None
