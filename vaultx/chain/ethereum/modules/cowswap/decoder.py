import logging
from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.cowswap.decoder import CowswapCommonDecoderWithVCOW
from vaultx.constants.assets import A_COW, A_GNO, A_VCOW
from vaultx.logging import VaultXLogsAdapter

if TYPE_CHECKING:
    from vaultx.chain.ethereum.node_inquirer import EthereumInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class CowswapDecoder(CowswapCommonDecoderWithVCOW):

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
            vcow_token=A_VCOW,
            cow_token=A_COW,
            gno_token=A_GNO,
        )
