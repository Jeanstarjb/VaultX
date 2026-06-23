from typing import TYPE_CHECKING

from vaultx.chain.decoding.types import CounterpartyDetails
from vaultx.chain.evm.decoding.weth.decoder import WethDecoderBase
from vaultx.chain.polygon_pos.modules.wmatic.constants import CPT_WMATIC
from vaultx.constants.assets import A_POL, A_WPOL

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.polygon_pos.node_inquirer import PolygonPOSInquirer
    from vaultx.user_messages import MessagesAggregator


class WmaticDecoder(WethDecoderBase):
    def __init__(
            self,
            polygon_pos_inquirer: 'PolygonPOSInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=polygon_pos_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            base_asset=A_POL.resolve_to_crypto_asset(),
            wrapped_token=A_WPOL.resolve_to_evm_token(),
            counterparty=CPT_WMATIC,
        )

    @staticmethod
    def counterparties() -> tuple[CounterpartyDetails, ...]:
        return (CounterpartyDetails(identifier=CPT_WMATIC, label='WMatic', image='matic.svg'),)
