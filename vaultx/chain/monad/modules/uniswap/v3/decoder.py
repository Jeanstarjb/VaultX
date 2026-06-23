from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.uniswap.v3.decoder import Uniswapv3CommonDecoder

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.monad.node_inquirer import MonadInquirer
    from vaultx.user_messages import MessagesAggregator

from .constants import UNISWAP_ROUTER_ADDRESSES, UNISWAP_V3_NFT_MANAGER


class Uniswapv3Decoder(Uniswapv3CommonDecoder):

    def __init__(
            self,
            evm_inquirer: 'MonadInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        super().__init__(
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            routers_addresses=UNISWAP_ROUTER_ADDRESSES,
            nft_manager=UNISWAP_V3_NFT_MANAGER,
        )
