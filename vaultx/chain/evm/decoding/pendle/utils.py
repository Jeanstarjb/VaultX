import logging
from http import HTTPStatus
from typing import TYPE_CHECKING

import requests

from vaultx.constants.prices import ZERO_PRICE
from vaultx.errors.misc import RemoteError, UnableToDecryptRemoteData
from vaultx.errors.serialization import DeserializationError
from vaultx.globaldb.cache import globaldb_set_general_cache_values
from vaultx.globaldb.handler import GlobalDBHandler
from vaultx.history.deserialization import deserialize_price
from vaultx.logging import VaultXLogsAdapter
from vaultx.serialization.deserialize import deserialize_evm_address
from vaultx.types import CacheType, ChainID, Price
from vaultx.utils.network import create_session, request_get_dict

if TYPE_CHECKING:
    from vaultx.assets.asset import EvmToken

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


def query_pendle_markets(chain: ChainID) -> None:
    """Query Pendle markets for a given chain and cache their addresses."""
    all_markets, all_sy_tokens = [], []
    session = create_session()
    try:
        for market_type in ('active', 'inactive'):  # query active and inactive markets
            response = session.get(url=f'https://api-v2.pendle.finance/core/v1/{chain.serialize()}/markets/{market_type}')
            if response.status_code != HTTPStatus.OK:
                log.error(
                    f'Pendle {market_type} markets query for {chain} failed '
                    f'with status {response.status_code} and message {response.text}',
                )
                return

            for market in response.json()['markets']:
                try:
                    all_markets.append(deserialize_evm_address(market['address']))
                    all_sy_tokens.append(deserialize_evm_address(market['sy'].split('-')[1]))
                except (DeserializationError, KeyError, IndexError, ValueError) as e:
                    msg = f'missing key {e!s}' if isinstance(e, KeyError) else f'{e!s}'
                    log.warning(f'Skipping pendle market entry {market} for {chain} due to {msg}')
                    continue

    except (requests.RequestException, TypeError, KeyError) as e:
        msg = f'missing key {e!s}' if isinstance(e, KeyError) else f'{e!s}'
        log.error(f'Failed to retrieve Pendle markets for {chain} due to {msg}')

    with GlobalDBHandler().conn.write_ctx() as write_cursor:
        globaldb_set_general_cache_values(
            write_cursor=write_cursor,
            key_parts=(CacheType.PENDLE_POOLS, str(chain.serialize())),
            values=all_markets,
        )
        globaldb_set_general_cache_values(
            write_cursor=write_cursor,
            key_parts=(CacheType.PENDLE_SY_TOKENS, str(chain.serialize())),
            values=all_sy_tokens,
        )


def query_pendle_price(token: 'EvmToken') -> Price:
    """Query USD price for a given Pendle PT/YT/SY/LP token"""
    try:
        result = request_get_dict(f'https://api-v2.pendle.finance/core/v1/{token.chain_id.serialize()}/assets/prices?addresses={token.evm_address}')
        return deserialize_price(result['prices'][token.evm_address.lower()])
    except (RemoteError, UnableToDecryptRemoteData, DeserializationError, TypeError, ValueError, KeyError) as e:  # noqa: E501
        msg = f'missing key {e!s}' if isinstance(e, KeyError) else f'{e!s}'
        log.error(f'Unable to query usd price of pendle wrapped token {token} due to {msg}')
        return ZERO_PRICE
