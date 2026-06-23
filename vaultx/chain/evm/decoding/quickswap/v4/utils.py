import logging
from typing import TYPE_CHECKING

from vaultx.chain.base.modules.quickswap.v4.constants import (
    QUICKSWAP_V4_NFT_MANAGER,
    QUICKSWAP_V4_POOL_DEPLOYER,
)
from vaultx.chain.evm.decoding.quickswap.utils import get_quickswap_algebra_position_price
from vaultx.chain.evm.decoding.quickswap.v4.constants import (
    QUICKSWAP_V4_NFT_MANAGER_ABI,
    QUICKSWAP_V4_POOL_ABI,
    QUICKSWAP_V4_POOL_INIT_CODE_HASH,
)
from vaultx.logging import VaultXLogsAdapter

if TYPE_CHECKING:
    from vaultx.assets.asset import EvmToken
    from vaultx.inquirer import Inquirer
    from vaultx.types import Price

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


def get_quickswap_v4_position_price(inquirer: 'Inquirer', token: 'EvmToken') -> 'Price':
    """Get the price of a Quickswap V4 LP position."""
    return get_quickswap_algebra_position_price(
        inquirer=inquirer,
        token=token,
        nft_manager=QUICKSWAP_V4_NFT_MANAGER,
        nft_manager_abi=QUICKSWAP_V4_NFT_MANAGER_ABI,
        pool_deployer=QUICKSWAP_V4_POOL_DEPLOYER,
        pool_abi=QUICKSWAP_V4_POOL_ABI,
        pool_init_code_hash=QUICKSWAP_V4_POOL_INIT_CODE_HASH,
    )
