import logging
from typing import TYPE_CHECKING

from vaultx.assets.asset import EvmToken
from vaultx.assets.utils import get_or_create_evm_token
from vaultx.chain.evm.contracts import EvmContract
from vaultx.chain.evm.decoding.curve.lend.balances import CurveControllerCommonBalances
from vaultx.errors.misc import NotERC20Conformant, NotERC721Conformant, RemoteError
from vaultx.errors.serialization import DeserializationError
from vaultx.logging import VaultXLogsAdapter
from vaultx.serialization.deserialize import deserialize_evm_address

if TYPE_CHECKING:
    from vaultx.chain.evm.decoding.decoder import EVMTransactionDecoder
    from vaultx.chain.evm.node_inquirer import EvmNodeInquirer
    from vaultx.types import ChecksumEvmAddress

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class CurveCrvusdBalances(CurveControllerCommonBalances):

    def __init__(
            self,
            evm_inquirer: 'EvmNodeInquirer',
            tx_decoder: 'EVMTransactionDecoder',
    ):
        super().__init__(
            evm_inquirer=evm_inquirer,
            tx_decoder=tx_decoder,
        )

    def get_collateral_and_borrowed_tokens(
            self,
            controller_address: 'ChecksumEvmAddress',
            controller_contract: EvmContract,
    ) -> tuple['EvmToken', 'EvmToken'] | None:
        """Retrieve the collateral and borrowed tokens for the specified controller.
        For crvUSD controllers the borrowed token will always be crvUSD.
        """
        try:
            return (
                get_or_create_evm_token(
                    userdb=self.evm_inquirer.database,
                    evm_address=deserialize_evm_address(self.evm_inquirer.call_contract(
                        contract_address=controller_address,
                        abi=controller_contract.abi,
                        method_name='collateral_token',
                    )),
                    chain_id=self.evm_inquirer.chain_id,
                ),
                EvmToken('eip155:1/erc20:0xf939E0A03FB07F59A73314E73794Be0E57ac1b4E'),  # crvUSD
            )
        except (RemoteError, DeserializationError, NotERC20Conformant, NotERC721Conformant) as e:
            log.error(
                f'Failed to load tokens for Curve crvUSD controller {controller_address} '
                f'on {self.evm_inquirer.chain_name} due to {e!s}',
            )
            return None
