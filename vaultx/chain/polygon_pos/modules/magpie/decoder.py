from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.magpie.decoder import MagpieCommonDecoder
from vaultx.chain.evm.types import string_to_evm_address

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.polygon_pos.node_inquirer import PolygonPOSInquirer
    from vaultx.user_messages import MessagesAggregator


class MagpieDecoder(MagpieCommonDecoder):
    def __init__(
            self,
            evm_inquirer: 'PolygonPOSInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            router_addresses=[
                string_to_evm_address('0xA6E941eaB67569ca4522f70d343714fF51d571c4'),  # v3.1
            ],
        )
