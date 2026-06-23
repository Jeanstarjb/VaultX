from typing import TYPE_CHECKING

from vaultx.chain.decoding.types import CounterpartyDetails
from vaultx.chain.evm.decoding.interfaces import EvmDecoderInterface

from .constants import SPARK_COUNTERPARTY_DETAILS

if TYPE_CHECKING:
    from vaultx.chain.decoding.types import CounterpartyDetails


class SparkCommonDecoder(EvmDecoderInterface):

    @staticmethod
    def counterparties() -> tuple['CounterpartyDetails', ...]:
        return (SPARK_COUNTERPARTY_DETAILS,)
