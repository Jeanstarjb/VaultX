from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.curve.lend.decoder import CurveLendCommonDecoder

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.optimism.node_inquirer import OptimismInquirer
    from vaultx.user_messages import MessagesAggregator


class CurvelendDecoder(CurveLendCommonDecoder):

    def __init__(
            self,
            optimism_inquirer: 'OptimismInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=optimism_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            leverage_zap=None,  # Optimism doesn't have leverage available as of 2024/11/22
        )
