from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.drips.v1.decoder import Dripsv1CommonDecoder
from vaultx.chain.evm.types import string_to_evm_address

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer
    from vaultx.user_messages import MessagesAggregator


class Dripsv1Decoder(Dripsv1CommonDecoder):

    def __init__(
            self,
            evm_inquirer: 'EvmNodeInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            drips_hub=string_to_evm_address('0x8715FA4d3831301Ae46EbF19bE37F7a2CA9655D3'),
        )
