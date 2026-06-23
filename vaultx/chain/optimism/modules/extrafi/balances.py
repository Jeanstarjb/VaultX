from typing import TYPE_CHECKING

from vaultx.assets.asset import Asset
from vaultx.chain.evm.decoding.extrafi.balances import ExtrafiCommonBalances

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.decoder import EVMTransactionDecoder
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer


class ExtrafiBalances(ExtrafiCommonBalances):

    def __init__(
            self,
            evm_inquirer: 'EvmNodeInquirer',
            tx_decoder: 'EVMTransactionDecoder',
    ):
        super().__init__(
            evm_inquirer=evm_inquirer,
            tx_decoder=tx_decoder,
            extrafi_token=Asset('eip155:10/erc20:0x2dAD3a13ef0C6366220f989157009e501e7938F8'),
        )
