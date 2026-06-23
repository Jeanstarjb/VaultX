from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.monerium.decoder import MoneriumCommonDecoder

from .constants import ARBITRUM_MONERIUM_ADDRESSES

if TYPE_CHECKING:
    from vaultx.chain.arbitrum_one.node_inquirer import ArbitrumOneInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.externalapis.monerium import Monerium
    from vaultx.user_messages import MessagesAggregator


class MoneriumDecoder(MoneriumCommonDecoder):

    def __init__(
            self,
            arbitrum_one_inquirer: 'ArbitrumOneInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
            monerium_api: 'Monerium | None',
    ) -> None:
        super().__init__(
            evm_inquirer=arbitrum_one_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            monerium_api=monerium_api,
            monerium_token_addresses=ARBITRUM_MONERIUM_ADDRESSES,
        )
