"""
This file is executed from `vaultx/tests/unit/test_search.py::test_db_persistence_after_search
as a logic in a subprocess. This is done to simulate the behavior of crashing the application.
"""
from uuid import uuid4

from vaultx.assets.asset import Asset, CustomAsset
from vaultx.config import default_data_directory
from vaultx.constants.assets import A_USD
from vaultx.db.filtering import AssetsFilterQuery
from vaultx.fval import FVal
from vaultx.globaldb.handler import GlobalDBHandler
from vaultx.logging import TRACE, add_logging_level
from vaultx.vaultx import VaultX
from vaultx.tests.utils.args import default_args
from vaultx.types import Price


def subprocess_sequence_for_test_db_persistence_after_search() -> None:
    """
    - Add a new custom asset
    - Search for the custom asset
    - Add a manual price for the custom asset
    - Crash the application
    """
    add_logging_level('TRACE', TRACE)
    data_dir = default_data_directory().parent / 'test_data'
    vaultx = VaultX(default_args(data_dir=data_dir))  # type: ignore
    create_new = (data_dir / 'users' / 'testuser' / 'vaultx.db').exists() is False
    vaultx.unlock_user(
        user='testuser',
        password='123',
        create_new=create_new,
        sync_approval='no',
        premium_credentials=None,
        resume_from_backup=False,
    )

    # check manual price of a newly added custom asset
    custom_asset_identifier = str(uuid4())
    GlobalDBHandler.add_asset(CustomAsset.initialize(
        identifier=custom_asset_identifier,
        name='Test Asset',
        custom_asset_type='test',
    ))

    # search the Test Asset
    GlobalDBHandler.search_assets(
        filter_query=AssetsFilterQuery.make(substring_search='Test Asset'),
        db=vaultx.data.db,
    )

    # add a manual price for the custom asset
    GlobalDBHandler.add_manual_latest_price(
        from_asset=Asset(custom_asset_identifier),
        to_asset=A_USD,
        price=Price(FVal(123)),
    )

    # using print to send the identifier in stdout to be parsed in get_identifier_from_stdout
    print(f'Identifier: {custom_asset_identifier}')  # noqa: T201


if __name__ == '__main__':
    subprocess_sequence_for_test_db_persistence_after_search()
