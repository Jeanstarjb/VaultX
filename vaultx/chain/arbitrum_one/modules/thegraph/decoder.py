from typing import TYPE_CHECKING

from vaultx.chain.arbitrum_one.modules.thegraph.constants import CONTRACT_STAKING
from vaultx.chain.evm.decoding.thegraph.decoder import ThegraphCommonDecoder
from vaultx.constants.assets import A_GRT_ARB

if TYPE_CHECKING:
    from vaultx.chain.arbitrum_one.node_inquirer import ArbitrumOneInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


class ThegraphDecoder(ThegraphCommonDecoder):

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
            native_asset=A_GRT_ARB,
            staking_contract=CONTRACT_STAKING,
        )
