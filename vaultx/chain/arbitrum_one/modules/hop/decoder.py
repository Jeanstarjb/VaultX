from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.hop.decoder import HopCommonDecoder

from .constants import BRIDGES, REWARD_CONTRACTS

if TYPE_CHECKING:
    from vaultx.chain.arbitrum_one.node_inquirer import ArbitrumOneInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


class HopDecoder(HopCommonDecoder):
    def __init__(
            self,
            arbitrum_one_inquirer: 'ArbitrumOneInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=arbitrum_one_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            bridges=BRIDGES,
            reward_contracts=REWARD_CONTRACTS,
        )
