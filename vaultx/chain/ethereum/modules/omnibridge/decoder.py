from typing import TYPE_CHECKING, Final

from vaultx.chain.evm.decoding.omnibridge.decoder import OmnibridgeCommonDecoder
from vaultx.chain.evm.types import string_to_evm_address
from vaultx.types import ChainID

if TYPE_CHECKING:
    from vaultx.chain.ethereum.node_inquirer import EthereumInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator

BRIDGE_ADDRESS: Final = string_to_evm_address('0x88ad09518695c6c3712AC10a214bE5109a655671')


class OmnibridgeDecoder(OmnibridgeCommonDecoder):

    def __init__(
            self,
            ethereum_inquirer: 'EthereumInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=ethereum_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            bridge_address=BRIDGE_ADDRESS,
            source_chain=ChainID.ETHEREUM,
            target_chain=ChainID.GNOSIS,
        )
