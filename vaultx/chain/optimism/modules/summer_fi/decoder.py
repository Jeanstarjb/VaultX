from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.summer_fi.decoder import SummerFiCommonDecoder
from vaultx.chain.evm.types import string_to_evm_address

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.optimism.node_inquirer import OptimismInquirer
    from vaultx.user_messages import MessagesAggregator


class SummerFiDecoder(SummerFiCommonDecoder):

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
            account_factory=string_to_evm_address('0xaaf64927BaFe68E389DE3627AA6b52D81bdA2323'),
        )
