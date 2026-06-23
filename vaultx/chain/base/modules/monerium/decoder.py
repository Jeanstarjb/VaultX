from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.monerium.decoder import MoneriumCommonDecoder

from .constants import BASE_MONERIUM_ADDRESSES

if TYPE_CHECKING:
    from vaultx.chain.base.node_inquirer import BaseInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.externalapis.monerium import Monerium
    from vaultx.user_messages import MessagesAggregator


class MoneriumDecoder(MoneriumCommonDecoder):

    def __init__(
            self,
            base_inquirer: 'BaseInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
            monerium_api: 'Monerium | None',
    ) -> None:
        super().__init__(
            evm_inquirer=base_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            monerium_api=monerium_api,
            monerium_token_addresses=BASE_MONERIUM_ADDRESSES,
        )
