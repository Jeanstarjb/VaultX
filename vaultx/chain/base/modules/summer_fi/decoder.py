from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.summer_fi.decoder import SummerFiCommonDecoder
from vaultx.chain.evm.types import string_to_evm_address

if TYPE_CHECKING:
    from vaultx.chain.base.node_inquirer import BaseInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


class SummerFiDecoder(SummerFiCommonDecoder):

    def __init__(
            self,
            base_inquirer: 'BaseInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=base_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            account_factory=string_to_evm_address('0x881CD31218f45a75F8ad543A3e1Af087f3986Ae0'),
        )
