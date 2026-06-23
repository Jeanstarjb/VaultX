from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.odos.v1.decoder import Odosv1DecoderBase

from .constants import ODOS_V1_ROUTER

if TYPE_CHECKING:
    from vaultx.chain.arbitrum_one.node_inquirer import ArbitrumOneInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


class Odosv1Decoder(Odosv1DecoderBase):
    def __init__(
            self,
            evm_inquirer: 'ArbitrumOneInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            router_address=ODOS_V1_ROUTER,
        )
