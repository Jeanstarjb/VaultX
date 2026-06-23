import logging
from typing import TYPE_CHECKING

from vaultx.chain.evm.decoding.gitcoin.decoder import GitcoinOldCommonDecoder
from vaultx.chain.evm.types import string_to_evm_address
from vaultx.logging import VaultXLogsAdapter

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.base import BaseEvmDecoderTools
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer
    from vaultx.user_messages import MessagesAggregator

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class GitcoinDecoder(GitcoinOldCommonDecoder):

    def __init__(
            self,
            evm_inquirer: 'EvmNodeInquirer',
            base_tools: 'BaseEvmDecoderTools',
            msg_aggregator: 'MessagesAggregator',
    ) -> None:
        GitcoinOldCommonDecoder.__init__(
            self,
            evm_inquirer=evm_inquirer,
            base_tools=base_tools,
            msg_aggregator=msg_aggregator,
            bulkcheckout_address=string_to_evm_address('0xb99080b9407436eBb2b8Fe56D45fFA47E9bb8877'),
        )
