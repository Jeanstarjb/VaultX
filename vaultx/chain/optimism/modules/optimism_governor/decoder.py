import logging
from typing import TYPE_CHECKING, Any

from vaultx.chain.decoding.types import CounterpartyDetails
from vaultx.chain.evm.decoding.constants import OPTIMISM_CPT_DETAILS
from vaultx.chain.evm.decoding.interfaces import GovernableDecoderInterface
from vaultx.chain.evm.types import string_to_evm_address
from vaultx.chain.optimism.constants import CPT_OPTIMISM
from vaultx.logging import VaultXLogsAdapter
from vaultx.types import ChecksumEvmAddress

if TYPE_CHECKING:
    from vaultx.chain.ethereum.node_inquirer import EthereumInquirer
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.user_messages import MessagesAggregator

GOVERNOR_ADDRESS = string_to_evm_address('0xcDF27F107725988f2261Ce2256bDfCdE8B382B10')


logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class OptimismGovernorDecoder(GovernableDecoderInterface):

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
            protocol=CPT_OPTIMISM,
            proposals_url='https://vote.optimism.io/proposals',
        )

    # -- DecoderInterface methods

    def addresses_to_decoders(self) -> dict[ChecksumEvmAddress, tuple[Any, ...]]:
        return {
            GOVERNOR_ADDRESS: (self._decode_governance,),
        }

    @staticmethod
    def counterparties() -> tuple[CounterpartyDetails, ...]:
        return (OPTIMISM_CPT_DETAILS,)
