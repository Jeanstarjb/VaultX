
import logging
from typing import TYPE_CHECKING

from vaultx.assets.asset import Asset
from vaultx.assets.utils import token_normalized_value_decimals
from vaultx.chain.evm.decoding.constants import ERC4626_ABI
from vaultx.constants.prices import ZERO_PRICE
from vaultx.errors.misc import RemoteError
from vaultx.logging import VaultXLogsAdapter
from vaultx.types import Price

if TYPE_CHECKING:
    from vaultx.assets.asset import EvmToken
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer
    from vaultx.inquirer import Inquirer

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


def get_umami_vault_token_price(
        inquirer: 'Inquirer',
        vault_token: 'EvmToken',
        evm_inquirer: 'EvmNodeInquirer',
) -> Price:
    """Gets token price for Umami vault.
    Multiplies vault's price per share by the underlying token's USD price.
    """
    try:
        price_per_share = evm_inquirer.call_contract(
            contract_address=vault_token.evm_address,
            abi=ERC4626_ABI,
            method_name='pps',
        )
    except RemoteError as e:
        log.error(f'Failed to get price per share for umami vault {vault_token.evm_address}: {e}')
        return ZERO_PRICE

    formatted_pps = token_normalized_value_decimals(
        token_amount=price_per_share,
        token_decimals=vault_token.decimals,
    )
    if vault_token.underlying_tokens is None:
        log.error(f'Umami vault token {vault_token.evm_address} missing underlying tokens')
        return ZERO_PRICE

    underlying_price = inquirer.find_usd_price(Asset(
        vault_token.underlying_tokens[0].get_identifier(evm_inquirer.chain_id),
    ))
    return Price(underlying_price * formatted_pps)
