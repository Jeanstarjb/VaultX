import logging
import traceback
from collections.abc import Callable
from typing import TYPE_CHECKING, NamedTuple

from vaultx.data_migrations.migrations.migration_1 import data_migration_1
from vaultx.data_migrations.migrations.migration_2 import data_migration_2
from vaultx.data_migrations.migrations.migration_3 import data_migration_3
from vaultx.data_migrations.migrations.migration_5 import data_migration_5
from vaultx.data_migrations.migrations.migration_10 import data_migration_10
from vaultx.data_migrations.migrations.migration_11 import data_migration_11
from vaultx.data_migrations.migrations.migration_20 import data_migration_20
from vaultx.data_migrations.migrations.migration_21 import data_migration_21
from vaultx.data_migrations.migrations.migration_22 import data_migration_22
from vaultx.data_migrations.migrations.migration_23 import data_migration_23
from vaultx.data_migrations.migrations.migration_24 import data_migration_24
from vaultx.data_migrations.migrations.migration_25 import data_migration_25
from vaultx.data_migrations.migrations.migration_26 import data_migration_26
from vaultx.data_migrations.migrations.migrations_13 import data_migration_13
from vaultx.data_migrations.migrations.migrations_14 import data_migration_14
from vaultx.data_migrations.migrations.migrations_18 import data_migration_18
from vaultx.data_migrations.migrations.migrations_19 import data_migration_19
from vaultx.logging import VaultXLogsAdapter

from .constants import LAST_USERDB_DATA_MIGRATION
from .progress import MigrationProgressHandler

if TYPE_CHECKING:
    from vaultx.vaultx import VaultX

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class MigrationRecord(NamedTuple):
    version: int
    function: Callable[['VaultX', MigrationProgressHandler], None]


MIGRATION_LIST = [  # remember to bump LAST_USERDB_DATA_MIGRATION if editing this
    MigrationRecord(version=1, function=data_migration_1),
    MigrationRecord(version=2, function=data_migration_2),
    MigrationRecord(version=3, function=data_migration_3),
    MigrationRecord(version=5, function=data_migration_5),
    MigrationRecord(version=10, function=data_migration_10),
    MigrationRecord(version=11, function=data_migration_11),
    MigrationRecord(version=13, function=data_migration_13),
    MigrationRecord(version=14, function=data_migration_14),
    MigrationRecord(version=18, function=data_migration_18),
    MigrationRecord(version=19, function=data_migration_19),
    MigrationRecord(version=20, function=data_migration_20),
    MigrationRecord(version=21, function=data_migration_21),
    MigrationRecord(version=22, function=data_migration_22),
    MigrationRecord(version=23, function=data_migration_23),
    MigrationRecord(version=24, function=data_migration_24),
    MigrationRecord(version=25, function=data_migration_25),
    MigrationRecord(version=26, function=data_migration_26),
]


class DataMigrationManager:

    def __init__(self, vaultx: 'VaultX'):
        self.vaultx = vaultx

    def maybe_migrate_data(self) -> None:
        with self.vaultx.data.db.conn.read_ctx() as cursor:
            last_migration_version = self.vaultx.data.db.get_setting(cursor, 'last_data_migration')

        self.progress_handler = MigrationProgressHandler(
            messages_aggregator=self.vaultx.msg_aggregator,
            target_version=LAST_USERDB_DATA_MIGRATION,
        )
        for migration in MIGRATION_LIST:
            if last_migration_version is not None and last_migration_version < migration.version:
                if self._perform_migration(migration) is False:
                    break  # a migration failed -- no point continuing

                log.debug(f'Successfully applied migration {migration.version}')
                last_migration_version = migration.version
                with self.vaultx.data.db.user_write() as write_cursor:
                    write_cursor.execute(
                        'INSERT OR REPLACE INTO settings(name, value) VALUES(?, ?)',
                        ('last_data_migration', last_migration_version),
                    )
        else:  # no break -- all migrations completed okay, so remember last one
            with self.vaultx.data.db.user_write() as write_cursor:
                write_cursor.execute(  # even if no migration happens we need to remember last one
                    'INSERT OR REPLACE INTO settings(name, value) VALUES(?, ?)',
                    ('last_data_migration', LAST_USERDB_DATA_MIGRATION),
                )

    def _perform_migration(self, migration: MigrationRecord) -> bool:
        """Performs a single data migration and returns boolean for success/failure"""
        self.progress_handler.new_round(version=migration.version)
        try:
            migration.function(self.vaultx, self.progress_handler)
        except BaseException as e:
            stacktrace = traceback.format_exc()
            error = f'Failed to run soft data migration to version {migration.version} due to {e!s}'  # noqa: E501
            self.vaultx.msg_aggregator.add_error(error)
            log.error(f'{error}\n{stacktrace}')
            return False

        return True
