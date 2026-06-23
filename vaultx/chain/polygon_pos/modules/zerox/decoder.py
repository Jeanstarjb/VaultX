from typing import TYPE_CHECKING

from vaultx.chain.ethereum.modules.zerox.constants import ZEROX_ROUTER
from vaultx.chain.evm.decoding.zerox.decoder import ZeroxCommonDecoder
from vaultx.chain.polygon_pos.modules.zerox.constants import (
    SETTLER_ROUTERS,
    ZEROX_FLASH_WALLET,
)

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.polygon_pos.node_inquirer import PolygonPOSInquirer
    from vaultx.user_messages import MessagesAggregator


class ZeroxDecoder(ZeroxCommonDecoder):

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
            router_address=ZEROX_ROUTER,
            flash_wallet_address=ZEROX_FLASH_WALLET,
            settler_routers_addresses=SETTLER_ROUTERS,
        )
