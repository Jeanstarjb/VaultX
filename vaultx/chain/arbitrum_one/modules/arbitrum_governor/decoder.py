import logging
from typing import TYPE_CHECKING, Any

from vaultx.chain.arbitrum_one.constants import ARBITRUM_ONE_CPT_DETAILS, CPT_ARBITRUM_ONE
from vaultx.chain.decoding.types import CounterpartyDetails
from vaultx.chain.evm.decoding.interfaces import GovernableDecoderInterface
from vaultx.logging import VaultXLogsAdapter
from vaultx.types import ChecksumEvmAddress

from .constants import GOVERNOR_ADDRESSES

if TYPE_CHECKING:
    from vaultx.chain.ethereum.node_inquirer import EthereumInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator


logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class ArbitrumGovernorDecoder(GovernableDecoderInterface):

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
            protocol=CPT_ARBITRUM_ONE,
            proposals_url='https://www.tally.xyz/gov/arbitrum/proposal',
        )

    # -- DecoderInterface methods

    def addresses_to_decoders(self) -> dict[ChecksumEvmAddress, tuple[Any, ...]]:
        return dict.fromkeys(GOVERNOR_ADDRESSES, (self._decode_governance,))

    @staticmethod
    def counterparties() -> tuple[CounterpartyDetails, ...]:
        return (ARBITRUM_ONE_CPT_DETAILS,)
