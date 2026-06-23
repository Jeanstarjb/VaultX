import logging
from typing import TYPE_CHECKING, Final

from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
from vaultx.chain.evm.decoding.decoder import EVMTransactionDecoder
from vaultx.chain.polygon_pos.modules.monerium.constants import V1_TO_V2_MONERIUM_MAPPINGS
from vaultx.chain.polygon_pos.tokens import POLYGON_MONERIUM_LEGACY_ADDRESSES
from vaultx.constants.assets import A_POL
from vaultx.logging import VaultXLogsAdapter
from vaultx.types import ChecksumEvmAddress

if TYPE_CHECKING:
    from vaultx.chain.polygon_pos.node_inquirer import PolygonPOSInquirer
    from vaultx.chain.polygon_pos.transactions import PolygonPOSTransactions
    from vaultx.db.dbhandler import DBHandler
    from vaultx.externalapis.monerium import Monerium
    from vaultx.premium.premium import Premium

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)

MONERIUM_V2_CONTRACTS_BLOCK: Final = 60733237


class PolygonPOSTransactionDecoder(EVMTransactionDecoder):

    def __init__(
            self,
            database: 'DBHandler',
            polygon_pos_inquirer: 'PolygonPOSInquirer',
            transactions: 'PolygonPOSTransactions',
            premium: 'Premium | None' = None,
            monerium: 'Monerium | None' = None,
    ):
        super().__init__(
            database=database,
            evm_inquirer=polygon_pos_inquirer,
            transactions=transactions,
            value_asset=A_POL.resolve_to_asset_with_oracles(),
            event_rules=[],
            misc_counterparties=[],
            base_tools=BaseEvmDecoderTools(
                database=database,
                evm_inquirer=polygon_pos_inquirer,
                is_non_conformant_erc721_fn=self._is_non_conformant_erc721,
                address_is_exchange_fn=self._address_is_exchange,
                exceptions_mappings=V1_TO_V2_MONERIUM_MAPPINGS,
            ),
            premium=premium,
            monerium=monerium,
            addresses_exceptions=dict.fromkeys(POLYGON_MONERIUM_LEGACY_ADDRESSES, MONERIUM_V2_CONTRACTS_BLOCK),  # noqa: E501
        )

    # -- methods that need to be implemented by child classes --

    @staticmethod
    def _is_non_conformant_erc721(address: ChecksumEvmAddress) -> bool:  # pylint: disable=unused-argument
        return False

    @staticmethod
    def _address_is_exchange(address: ChecksumEvmAddress) -> str | None:  # pylint: disable=unused-argument
        return None
