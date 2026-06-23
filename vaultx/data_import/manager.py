from pathlib import Path
from typing import TYPE_CHECKING, Any

from vaultx.data_import.importers.binance import BinanceImporter
from vaultx.data_import.importers.bisq_trades import BisqTradesImporter
from vaultx.data_import.importers.bitcoin_tax import BitcoinTaxImporter
from vaultx.data_import.importers.bitmex import BitMEXImporter
from vaultx.data_import.importers.bitstamp import BitstampTransactionsImporter
from vaultx.data_import.importers.bittrex import BittrexImporter
from vaultx.data_import.importers.blockfi_trades import BlockfiTradesImporter
from vaultx.data_import.importers.blockfi_transactions import BlockfiTransactionsImporter
from vaultx.data_import.importers.blockpit import BlockpitImporter
from vaultx.data_import.importers.coinbasepro import CoinbaseProImporter
from vaultx.data_import.importers.coinledger import CoinledgerImporter
from vaultx.data_import.importers.cointracking import CointrackingImporter
from vaultx.data_import.importers.cryptocom import CryptocomImporter
from vaultx.data_import.importers.kucoin import KucoinImporter
from vaultx.data_import.importers.nexo import NexoImporter
from vaultx.data_import.importers.vaultx_events import VaultXGenericEventsImporter
from vaultx.data_import.importers.vaultx_trades import VaultXGenericTradesImporter
from vaultx.data_import.importers.shapeshift_trades import ShapeshiftTradesImporter
from vaultx.data_import.importers.uphold_transactions import UpholdTransactionsImporter
from vaultx.db.dbhandler import DBHandler
from vaultx.utils.mixins.enums import SerializableEnumNameMixin

if TYPE_CHECKING:
    from vaultx.data_import.utils import BaseExchangeImporter


class DataImportSource(SerializableEnumNameMixin):
    COINTRACKING = 1
    CRYPTOCOM = 2
    BLOCKFI_TRANSACTIONS = 3
    BLOCKFI_TRADES = 4
    NEXO = 5
    SHAPESHIFT_TRADES = 6
    UPHOLD_TRANSACTIONS = 7
    BISQ_TRADES = 8
    BINANCE = 9
    ROTKI_TRADES = 10
    ROTKI_EVENTS = 11
    BITCOIN_TAX = 12
    BITMEX_WALLET_HISTORY = 13
    BITSTAMP = 14
    BITTREX = 15
    KUCOIN = 16
    BLOCKPIT = 17
    COINLEDGER = 18
    COINBASEPRO = 19


class CSVDataImporter:
    """This class is responsible for importation of csv files."""
    def __init__(self, db: DBHandler):
        self.db = db

    def import_csv(
            self,
            source: DataImportSource,
            filepath: Path,
            **kwargs: Any,
    ) -> tuple[bool, str]:
        """Imports csv data from `filepath`.`source` determines the format of the file.
        Returns (True, '') if imported successfully and (False, message) otherwise."""
        importer: BaseExchangeImporter

        if source == DataImportSource.COINTRACKING:
            importer = CointrackingImporter(db=self.db)
        elif source == DataImportSource.CRYPTOCOM:
            importer = CryptocomImporter(db=self.db)
        elif source == DataImportSource.BLOCKFI_TRANSACTIONS:
            importer = BlockfiTransactionsImporter(db=self.db)
        elif source == DataImportSource.BLOCKFI_TRADES:
            importer = BlockfiTradesImporter(db=self.db)
        elif source == DataImportSource.NEXO:
            importer = NexoImporter(db=self.db)
        elif source == DataImportSource.SHAPESHIFT_TRADES:
            importer = ShapeshiftTradesImporter(db=self.db)
        elif source == DataImportSource.UPHOLD_TRANSACTIONS:
            importer = UpholdTransactionsImporter(db=self.db)
        elif source == DataImportSource.BISQ_TRADES:
            importer = BisqTradesImporter(db=self.db)
        elif source == DataImportSource.BINANCE:
            importer = BinanceImporter(db=self.db)
        elif source == DataImportSource.ROTKI_TRADES:
            importer = VaultXGenericTradesImporter(db=self.db)
        elif source == DataImportSource.ROTKI_EVENTS:
            importer = VaultXGenericEventsImporter(db=self.db)
        elif source == DataImportSource.BITCOIN_TAX:
            importer = BitcoinTaxImporter(db=self.db)
        elif source == DataImportSource.BITMEX_WALLET_HISTORY:
            importer = BitMEXImporter(db=self.db)
        elif source == DataImportSource.BITSTAMP:
            importer = BitstampTransactionsImporter(db=self.db)
        elif source == DataImportSource.BITTREX:
            importer = BittrexImporter(db=self.db)
        elif source == DataImportSource.KUCOIN:
            importer = KucoinImporter(db=self.db)
        elif source == DataImportSource.BLOCKPIT:
            importer = BlockpitImporter(db=self.db)
        elif source == DataImportSource.COINLEDGER:
            importer = CoinledgerImporter(db=self.db)
        elif source == DataImportSource.COINBASEPRO:
            importer = CoinbaseProImporter(db=self.db)
        else:
            raise AssertionError(f'Unknown DataImportSource value {source}')

        success, msg = importer.import_csv(filepath=filepath, **kwargs)
        return success, msg
