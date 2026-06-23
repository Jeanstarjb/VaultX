from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.morpho.decoder import MorphoCommonDecoder

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.hyperliquid.node_inquirer import HyperliquidInquirer
    from vaultx.user_messages import MessagesAggregator


class MorphoDecoder(MorphoCommonDecoder):

    def __init__(
            self,
            evm_inquirer: 'HyperliquidInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            bundlers=set(),
            adapters=set(),
        )
