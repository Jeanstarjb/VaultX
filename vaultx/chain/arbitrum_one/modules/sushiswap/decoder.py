from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.sushiswap.decoder import SushiswapCommonDecoder

if TYPE_CHECKING:
    from vaultx.chain.arbitrum_one.node_inquirer import ArbitrumOneInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


class SushiswapDecoder(SushiswapCommonDecoder):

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
        )
