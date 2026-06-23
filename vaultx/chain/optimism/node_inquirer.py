import logging
from typing import TYPE_CHECKING, Literal

from vaultx.chain.constants import DEFAULT_RPC_TIMEOUT
from vaultx.chain.evm.constants import BALANCE_SCANNER_ADDRESS
from vaultx.chain.evm.contracts import EvmContracts
from vaultx.chain.evm.node_inquirer import DSProxyInquirerWithCacheData
from vaultx.chain.evm.types import string_to_evm_address
from vaultx.constants.assets import A_ETH
from vaultx.fval import FVal
from vaultx.greenlets.manager import GreenletManager
from vaultx.logging import VaultXLogsAdapter
from vaultx.types import ChainID, ChecksumEvmAddress, EVMTxHash, SupportedBlockchain

from .constants import (
    ARCHIVE_NODE_CHECK_ADDRESS,
    ARCHIVE_NODE_CHECK_BLOCK,
    ARCHIVE_NODE_CHECK_EXPECTED_BALANCE,
    PRUNED_NODE_CHECK_TX_HASH,
)

if TYPE_CHECKING:
    from vaultx.db.dbhandler import DBHandler
    from vaultx.externalapis.blockscout import Blockscout
    from vaultx.externalapis.etherscan import Etherscan
    from vaultx.externalapis.routescan import Routescan

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class OptimismInquirer(DSProxyInquirerWithCacheData):

    def __init__(
            self,
            greenlet_manager: GreenletManager,
            database: 'DBHandler',
            etherscan: 'Etherscan',
            blockscout: 'Blockscout',
            routescan: 'Routescan',
            rpc_timeout: int = DEFAULT_RPC_TIMEOUT,
    ) -> None:
        contracts = EvmContracts[Literal[ChainID.OPTIMISM]](chain_id=ChainID.OPTIMISM)
        super().__init__(
            greenlet_manager=greenlet_manager,
            database=database,
            etherscan=etherscan,
            blockscout=blockscout,
            routescan=routescan,
            blockchain=SupportedBlockchain.OPTIMISM,
            contracts=contracts,
            rpc_timeout=rpc_timeout,
            contract_multicall=contracts.contract(string_to_evm_address('0x2DC0E2aa608532Da689e89e237dF582B783E552C')),
            contract_scan=contracts.contract(BALANCE_SCANNER_ADDRESS),
            dsproxy_registry=contracts.contract(string_to_evm_address('0x283Cc5C26e53D66ed2Ea252D986F094B37E6e895')),
            native_token=A_ETH.resolve_to_crypto_asset(),
        )

    # -- Implementation of EvmNodeInquirer base methods --

    def _get_pruned_check_tx_hash(self) -> EVMTxHash:
        return PRUNED_NODE_CHECK_TX_HASH

    def _get_archive_check_data(self) -> tuple[ChecksumEvmAddress, int, FVal]:
        return (
            ARCHIVE_NODE_CHECK_ADDRESS,
            ARCHIVE_NODE_CHECK_BLOCK,
            ARCHIVE_NODE_CHECK_EXPECTED_BALANCE,
        )
