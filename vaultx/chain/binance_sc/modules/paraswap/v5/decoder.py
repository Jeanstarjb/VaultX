from typing import TYPE_CHECKING

from vaultx.chain.binance_sc.modules.paraswap.v5.constants import PARASWAP_FEE_CLAIMER
from vaultx.chain.ethereum.modules.paraswap.v5.constants import PARASWAP_AUGUSTUS_ROUTER
from vaultx.chain.evm.decoding.paraswap.v5.decoder import Paraswapv5CommonDecoder

if TYPE_CHECKING:
    from vaultx.chain.binance_sc.node_inquirer import BinanceSCInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


class Paraswapv5Decoder(Paraswapv5CommonDecoder):

    def __init__(
            self,
            evm_inquirer: 'BinanceSCInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            router_address=PARASWAP_AUGUSTUS_ROUTER,
            fee_receiver_address=PARASWAP_FEE_CLAIMER,
        )
