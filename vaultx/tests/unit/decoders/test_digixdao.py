from typing import TYPE_CHECKING

import pytest

from vaultx.chain.decoding.constants import CPT_GAS
from vaultx.chain.ethereum.modules.digixdao.constants import (
    A_DGD,
    CPT_DIGIXDAO,
    DIGIX_DGD_ETH_REFUND_CONTRACT,
)
from vaultx.chain.evm.constants import ZERO_ADDRESS
from vaultx.constants.assets import A_ETH
from vaultx.fval import FVal
from vaultx.history.events.structures.evm_event import EvmEvent
from vaultx.history.events.structures.types import HistoryEventSubType, HistoryEventType
from vaultx.tests.utils.ethereum import get_decoded_events_of_transaction
from vaultx.types import Location, TimestampMS, deserialize_evm_tx_hash

if TYPE_CHECKING:
    from vaultx.chain.ethereum.node_inquirer import EthereumInquirer
    from vaultx.types import ChecksumEvmAddress


@pytest.mark.vcr(filter_query_parameters=['apikey'])
@pytest.mark.parametrize('ethereum_accounts', [['0x1be16126a372F15Cfc29a91b848AfDcCfcD9C49A']])
def test_refund_dgd(
        ethereum_inquirer: 'EthereumInquirer',
        ethereum_accounts: list['ChecksumEvmAddress'],
) -> None:
    tx_hash = deserialize_evm_tx_hash('0x34d616263b24cad995a58320d910ee6a2b7fc71c0231c94776845ecb158effe0')  # noqa: E501
    events, _ = get_decoded_events_of_transaction(evm_inquirer=ethereum_inquirer, tx_hash=tx_hash)
    assert events == [EvmEvent(
        tx_ref=tx_hash,
        sequence_index=0,
        timestamp=(timestamp := TimestampMS(1710097595000)),
        location=Location.ETHEREUM,
        event_type=HistoryEventType.SPEND,
        event_subtype=HistoryEventSubType.FEE,
        asset=A_ETH,
        amount=(gas_amount := FVal('0.003409248406470825')),
        location_label=(user_address := ethereum_accounts[0]),
        notes=f'Burn {gas_amount} ETH for gas',
        counterparty=CPT_GAS,
    ), EvmEvent(
        tx_ref=tx_hash,
        sequence_index=1,
        timestamp=timestamp,
        location=Location.ETHEREUM,
        event_type=HistoryEventType.SPEND,
        event_subtype=HistoryEventSubType.BURN,
        asset=A_DGD,
        amount=(spend_amount := FVal('6.72')),
        location_label=user_address,
        notes=f'Burn {spend_amount} DGD for ETH',
        counterparty=CPT_DIGIXDAO,
        address=ZERO_ADDRESS,
    ), EvmEvent(
        tx_ref=tx_hash,
        sequence_index=2,
        timestamp=timestamp,
        location=Location.ETHEREUM,
        event_type=HistoryEventType.RECEIVE,
        event_subtype=HistoryEventSubType.REFUND,
        asset=A_ETH,
        amount=(receive_amount := FVal('1.29732407616')),
        location_label=user_address,
        notes=f'Receive refund of {receive_amount} ETH',
        counterparty=CPT_DIGIXDAO,
        address=DIGIX_DGD_ETH_REFUND_CONTRACT,
    )]
