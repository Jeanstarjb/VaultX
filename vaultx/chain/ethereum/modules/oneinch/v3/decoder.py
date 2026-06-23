from typing import TYPE_CHECKING

from vaultx.chain.decoding.types import CounterpartyDetails
from vaultx.chain.evm.decoding.oneinch.decoder import OneinchCommonDecoder
from vaultx.chain.evm.decoding.oneinch.v4.decoder import Oneinchv3n4DecoderBase

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer
    from vaultx.user_messages import MessagesAggregator

from ..constants import CPT_ONEINCH_V3
from .constants import ONEINCH_V3_MAINNET_ROUTER


class Oneinchv3Decoder(Oneinchv3n4DecoderBase):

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
            router_address=ONEINCH_V3_MAINNET_ROUTER,
            counterparty=CPT_ONEINCH_V3,
        )

    # -- DecoderInterface methods

    @staticmethod
    def counterparties() -> tuple[CounterpartyDetails, ...]:
        return OneinchCommonDecoder.generate_counterparty_details(CPT_ONEINCH_V3)
