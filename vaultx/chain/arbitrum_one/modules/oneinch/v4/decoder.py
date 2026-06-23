from typing import TYPE_CHECKING

from vaultx.chain.ethereum.modules.oneinch.constants import CPT_ONEINCH_V4
from vaultx.chain.evm.decoding.oneinch.v4.constants import ONEINCH_V4_ROUTER
from vaultx.chain.evm.decoding.oneinch.v4.decoder import Oneinchv3n4DecoderBase

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer
    from vaultx.user_messages import MessagesAggregator


class Oneinchv4Decoder(Oneinchv3n4DecoderBase):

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
            router_address=ONEINCH_V4_ROUTER,
            counterparty=CPT_ONEINCH_V4,
        )
