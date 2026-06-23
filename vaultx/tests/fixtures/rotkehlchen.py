import base64
import json
from collections.abc import Generator
from contextlib import ExitStack
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

import pytest

import vaultx.tests.utils.exchanges as exchange_tests
from vaultx.api.server import APIServer
from vaultx.chain.evm.node_inquirer import _connect_task_prefix
from vaultx.constants.misc import DEFAULT_MAX_LOG_SIZE_IN_MB
from vaultx.data_migrations.constants import LAST_USERDB_DATA_MIGRATION
from vaultx.db.settings import CachedSettings, DBSettings, ModifiableDBSettings
from vaultx.db.updates import VaultXDataUpdater
from vaultx.exchanges.constants import EXCHANGES_WITH_PASSPHRASE, EXCHANGES_WITHOUT_API_SECRET
from vaultx.externalapis.etherscan import Etherscan
from vaultx.history.price import PriceHistorian
from vaultx.history.types import HistoricalPriceOracle
from vaultx.inquirer import Inquirer
from vaultx.premium.premium import Premium, PremiumCredentials, SubscriptionStatus
from vaultx.vaultx import VaultX
from vaultx.tests.utils.api import create_api_server
from vaultx.tests.utils.args import default_args
from vaultx.tests.utils.blockchain import maybe_modify_rpc_nodes
from vaultx.tests.utils.constants import (
    DEFAULT_TESTS_MAIN_CURRENCY,
    TEST_PREMIUM_DB_SIZE_LIMIT,
    TEST_PREMIUM_DEVICE_LIMIT,
    TEST_PREMIUM_ETH_STAKED_LIMIT,
    TEST_PREMIUM_HISTORY_EVENTS_LIMIT,
    TEST_PREMIUM_PNL_EVENTS_LIMIT,
    TEST_PREMIUM_PNL_REPORTS_LOOKUP_LIMIT,
)
from vaultx.tests.utils.database import (
    _use_prepared_db,
    add_blockchain_accounts_to_db,
    add_manually_tracked_balances_to_test_db,
    add_settings_to_test_db,
    add_tags_to_test_db,
    maybe_include_beaconchain_key,
    maybe_include_blockscout_key,
    maybe_include_cryptocompare_key,
    maybe_include_etherscan_key,
    mock_db_schema_sanity_check,
    perform_new_db_unlock_actions,
    run_no_db_upgrades,
)
from vaultx.tests.utils.decoders import patch_decoder_reload_data
from vaultx.tests.utils.ethereum import wait_until_all_nodes_connected
from vaultx.tests.utils.evm import maybe_mock_evm_inquirer
from vaultx.tests.utils.factories import make_random_b64bytes
from vaultx.tests.utils.history import maybe_mock_historical_price_queries
from vaultx.tests.utils.inquirer import inquirer_inject_evm_managers_set_order
from vaultx.tests.utils.mock import mock_proxies, patch_etherscan_request
from vaultx.tests.utils.solana import patch_solana_inquirer_nodes
from vaultx.tests.utils.substrate import wait_until_all_substrate_nodes_connected
from vaultx.types import (
    AVAILABLE_MODULES_MAP,
    Location,
    SupportedBlockchain,
    Timestamp,
)
from vaultx.user_messages import MessagesAggregator

if TYPE_CHECKING:
    from vaultx.exchanges.exchange import ExchangeInterface


@pytest.fixture(name='should_mock_settings')
def fixture_should_mock_settings():
    return True


@pytest.fixture(name='start_with_logged_in_user')
def fixture_start_with_logged_in_user():
    return True


@pytest.fixture(name='start_with_valid_premium')
def fixture_start_with_valid_premium():
    return False


@pytest.fixture(name='legacy_messages_via_websockets')
def fixture_legacy_messages_via_websockets():
    """Decide whether vaultx notifier will be instantiated for message aggregator in tests"""
    return False


@pytest.fixture(name='vaultx_premium_credentials')
def fixture_vaultx_premium_credentials() -> PremiumCredentials:
    return PremiumCredentials(
        given_api_key=base64.b64encode(make_random_b64bytes(128)).decode(),
        given_api_secret=base64.b64encode(make_random_b64bytes(128)).decode(),
    )


@pytest.fixture(name='premium_limits_override')
def fixture_premium_limits_override() -> dict[str, int]:
    """Override specific premium limits. Return empty dict for defaults."""
    return {}


@pytest.fixture(name='vaultx_premium_object')
def fixture_vaultx_premium_object(
        vaultx_premium_credentials,
        username,
        premium_limits_override: dict[str, int],
) -> Premium:
    """Create an active vaultx premium object with valid credentials"""
    premium = Premium(
        credentials=vaultx_premium_credentials,
        username=username,
        msg_aggregator=MessagesAggregator(),
        db=None,  # type: ignore # Since the fixture loads before others it was causing errors with the api fixture since the user folder already exists. Needs a bit of work to be figured out but is only used for the premium devices
    )
    premium.status = SubscriptionStatus.ACTIVE
    default_limits = {
        'limit_of_devices': TEST_PREMIUM_DEVICE_LIMIT,
        'max_backup_size_mb': TEST_PREMIUM_DB_SIZE_LIMIT,
        'pnl_events_limit': TEST_PREMIUM_PNL_EVENTS_LIMIT,
        'history_events_limit': TEST_PREMIUM_HISTORY_EVENTS_LIMIT,
        'reports_lookup_limit': TEST_PREMIUM_PNL_REPORTS_LOOKUP_LIMIT,
        'eth_staked_limit': TEST_PREMIUM_ETH_STAKED_LIMIT,
    }
    default_limits.update(premium_limits_override)
    premium._cached_limits = default_limits  # type: ignore[assignment]
    return premium


@pytest.fixture(name='data_migration_version', scope='session')
def fixture_data_migration_version() -> int:
    return LAST_USERDB_DATA_MIGRATION


@pytest.fixture(name='max_size_in_mb_all_logs')
def fixture_max_size_in_mb_all_logs() -> int:
    return DEFAULT_MAX_LOG_SIZE_IN_MB


@pytest.fixture(name='cli_args')
def fixture_cli_args(data_dir, ethrpc_endpoint, max_size_in_mb_all_logs):
    return default_args(data_dir=data_dir, ethrpc_endpoint=ethrpc_endpoint, max_size_in_mb_all_logs=max_size_in_mb_all_logs)  # noqa: E501


@pytest.fixture(name='perform_upgrades_at_unlock')
def fixture_perform_upgrades_at_unlock():
    """Perform user DB upgrades as normal during user unlock"""
    return True


@pytest.fixture(name='skip_sync_globaldb_assets')
def fixture_skip_sync_globaldb_assets():
    """Skip syncing globaldb assets with user db.
    Needed for tests with older dbs where the history_events `ignored` column isn't present
    and the test has to not run the DB upgrades.
    """
    return False


@pytest.fixture(name='add_accounts_to_db')
def fixture_add_blockchain_accounts_to_db():
    """If True, adds blockchain accounts to the db at unlock"""
    return True


@pytest.fixture(name='new_db_unlock_actions')
def fixture_new_db_unlock_actions():
    """Overwrite actions to perform at unlock of a fresh DB. None means overwrite with nothing.

    Otherwise it's a sequence of actions to overwrite it with. Valid actions are:
    ('rpc_nodes',)

    Default is just to write rpc nodes in the DB
    """
    return ('rpc_nodes',)


def patch_and_enter_before_unlock(
        vaultx,
        stack,
        network_mocking,
        ethereum_modules,
        ksm_rpc_endpoint,
        ethereum_manager_connect_at_start,
        optimism_manager_connect_at_start,
        polygon_pos_manager_connect_at_start,
        arbitrum_one_manager_connect_at_start,
        gnosis_manager_connect_at_start,
        base_manager_connect_at_start,
        scroll_manager_connect_at_start,
        binance_sc_manager_connect_at_start,
        hyperliquid_manager_connect_at_start,
        monad_manager_connect_at_start,
        kusama_manager_connect_at_start,
        have_decoders,
        use_custom_database,
        new_db_unlock_actions,
        perform_upgrades_at_unlock,
        should_mock_settings=True,
) -> None:
    # Do not connect to the usual nodes at start by default. Do not want to spam
    # them during our tests. It's configurable per test, with the default being nothing
    def mock_get_rpc_nodes(blockchain, only_active):  # pylint: disable=unused-argument
        if network_mocking is True:
            return []

        if blockchain == SupportedBlockchain.ETHEREUM:
            return ethereum_manager_connect_at_start
        elif blockchain == SupportedBlockchain.OPTIMISM:
            return optimism_manager_connect_at_start
        elif blockchain == SupportedBlockchain.POLYGON_POS:
            return polygon_pos_manager_connect_at_start
        elif blockchain == SupportedBlockchain.ARBITRUM_ONE:
            return arbitrum_one_manager_connect_at_start
        elif blockchain == SupportedBlockchain.SCROLL:
            return scroll_manager_connect_at_start
        elif blockchain == SupportedBlockchain.GNOSIS:
            return gnosis_manager_connect_at_start
        elif blockchain == SupportedBlockchain.BASE:
            return base_manager_connect_at_start
        elif blockchain == SupportedBlockchain.BINANCE_SC:
            return binance_sc_manager_connect_at_start
        elif blockchain == SupportedBlockchain.HYPERLIQUID:
            return hyperliquid_manager_connect_at_start
        elif blockchain == SupportedBlockchain.MONAD:
            return monad_manager_connect_at_start

        raise AssertionError(f'Got to get_rpc_nodes during test with unknown {blockchain=}')
    evm_rpcconnect_patch = patch(
        'vaultx.db.dbhandler.DBHandler.get_rpc_nodes',
        side_effect=mock_get_rpc_nodes,
    )

    ksm_rpcconnect_patch = patch(
        'vaultx.vaultx.KUSAMA_NODES_TO_CONNECT_AT_START',
        new=kusama_manager_connect_at_start,
    )
    # don't perform checks for updates
    vaultx_updates_patch = patch(
        'vaultx.db.updates.VaultXDataUpdater.check_for_updates',
        autospec=True,
    )

    # And now enter all patched contexts
    stack.enter_context(evm_rpcconnect_patch)
    stack.enter_context(ksm_rpcconnect_patch)
    stack.enter_context(vaultx_updates_patch)

    # Mock the initial get settings to include the specified ethereum modules
    if should_mock_settings:
        def mock_get_settings(_cursor) -> DBSettings:
            return DBSettings(
                active_modules=ethereum_modules,
                ksm_rpc_endpoint=ksm_rpc_endpoint,
                main_currency=DEFAULT_TESTS_MAIN_CURRENCY,
            )
        settings_patch = patch.object(vaultx, 'get_settings', side_effect=mock_get_settings)
        stack.enter_context(settings_patch)

    if have_decoders is False:  # do not initialize the decoders at all -- saves time
        no_decoder_patch = patch('vaultx.chain.evm.decoding.decoder.EVMTransactionDecoder.__init__', side_effect=lambda **kwargs: None)  # noqa: E501
        stack.enter_context(no_decoder_patch)

    if use_custom_database is not None:
        stack.enter_context(mock_db_schema_sanity_check())

    if new_db_unlock_actions is None:
        new_db_unlock_actions_patch = patch('vaultx.vaultx.VaultX._perform_new_db_actions', side_effect=lambda *args: None)  # noqa: E501
    else:
        def actions_after_unlock(self) -> None:
            perform_new_db_unlock_actions(db=self.data.db, new_db_unlock_actions=new_db_unlock_actions)  # noqa: E501

        new_db_unlock_actions_patch = patch('vaultx.vaultx.VaultX._perform_new_db_actions', side_effect=actions_after_unlock, autospec=True)  # noqa: E501
    stack.enter_context(new_db_unlock_actions_patch)
    # disable migrations at unlock for tests
    stack.enter_context(patch(
        'vaultx.data_migrations.manager.DataMigrationManager.maybe_migrate_data',
        side_effect=lambda *args: None,
    ))
    if perform_upgrades_at_unlock is False:
        upgrades_patch = patch(
            'vaultx.db.upgrade_manager.DBUpgradeManager.run_upgrades',
            side_effect=run_no_db_upgrades,
            autospec=True,
        )
        stack.enter_context(upgrades_patch)


def patch_no_op_unlock(vaultx, stack, should_mock_settings=True) -> None:
    patch_and_enter_before_unlock(
        vaultx=vaultx,
        stack=stack,
        network_mocking=True,
        ethereum_modules=[],
        ksm_rpc_endpoint='',
        ethereum_manager_connect_at_start=[],
        optimism_manager_connect_at_start=[],
        polygon_pos_manager_connect_at_start=[],
        arbitrum_one_manager_connect_at_start=[],
        gnosis_manager_connect_at_start=[],
        base_manager_connect_at_start=[],
        scroll_manager_connect_at_start=[],
        binance_sc_manager_connect_at_start=[],
        hyperliquid_manager_connect_at_start=[],
        monad_manager_connect_at_start=[],
        kusama_manager_connect_at_start=[],
        have_decoders=False,
        use_custom_database=False,
        new_db_unlock_actions=None,
        perform_upgrades_at_unlock=False,
        should_mock_settings=should_mock_settings,
    )


def initialize_mock_vaultx_instance(
        vaultx,
        start_with_logged_in_user,
        start_with_valid_premium,
        db_password,
        vaultx_premium_object,
        username,
        blockchain_accounts,
        include_etherscan_key,
        include_beaconchain_key,
        include_cryptocompare_key,
        include_blockscout_key,
        should_mock_price_queries,
        mocked_price_queries,
        ethereum_modules,
        db_settings,
        ignored_assets,
        tags,
        manually_tracked_balances,
        default_mock_price_value,
        ethereum_manager_connect_at_start,
        optimism_manager_connect_at_start,
        polygon_pos_manager_connect_at_start,
        arbitrum_one_manager_connect_at_start,
        gnosis_manager_connect_at_start,
        base_manager_connect_at_start,
        scroll_manager_connect_at_start,
        binance_sc_manager_connect_at_start,
        hyperliquid_manager_connect_at_start,
        monad_manager_connect_at_start,
        kusama_manager_connect_at_start,
        ksm_rpc_endpoint,
        max_tasks_num,
        legacy_messages_via_websockets,
        data_migration_version,
        use_custom_database,
        user_data_dir,
        perform_upgrades_at_unlock,
        new_db_unlock_actions,
        current_price_oracles_order,
        network_mocking,
        have_decoders,
        add_accounts_to_db,
        latest_accounting_rules,
        latest_accounting_rules_data,
        initialize_accounting_rules,
        should_mock_settings=True,
        historical_price_oracles_order=None,
) -> None:
    if not start_with_logged_in_user:
        return

    original_unlock = vaultx.data.unlock

    def augmented_unlock(
            username: str,
            password: str,
            create_new: bool,
            resume_from_backup: bool,
            initial_settings: ModifiableDBSettings | None = None,
    ):
        """This is an augmented_unlock for the tests where after the original data.unlock
        happening in the start of vaultx.unlock_user() we also add various fixture data
        to the DB so they can be picked up by the rest of the unlock function logic"""
        return_value = original_unlock(
            username=username,
            password=password,
            create_new=create_new,
            initial_settings=initial_settings,
            resume_from_backup=resume_from_backup,
        )
        add_settings_to_test_db(vaultx.data.db, db_settings, ignored_assets, data_migration_version)
        maybe_include_etherscan_key(vaultx.data.db, include_etherscan_key)
        maybe_include_beaconchain_key(vaultx.data.db, include_beaconchain_key)
        maybe_include_cryptocompare_key(vaultx.data.db, include_cryptocompare_key)
        maybe_include_blockscout_key(vaultx.data.db, include_blockscout_key)
        if add_accounts_to_db is True:
            add_blockchain_accounts_to_db(vaultx.data.db, blockchain_accounts)
        add_tags_to_test_db(vaultx.data.db, tags)
        add_manually_tracked_balances_to_test_db(vaultx.data.db, manually_tracked_balances)
        return return_value

    data_unlock_patch = patch.object(vaultx.data, 'unlock', side_effect=augmented_unlock)

    create_new = True
    if use_custom_database is not None:
        _use_prepared_db(user_data_dir, use_custom_database)
        create_new = False

    with ExitStack() as stack:
        stack.enter_context(data_unlock_patch)
        stack.enter_context(patch.object(Etherscan, 'detect_api_key_tier', return_value=None))
        patch_and_enter_before_unlock(
            vaultx=vaultx,
            stack=stack,
            network_mocking=network_mocking,
            ethereum_modules=ethereum_modules,
            ksm_rpc_endpoint=ksm_rpc_endpoint,
            ethereum_manager_connect_at_start=ethereum_manager_connect_at_start,
            optimism_manager_connect_at_start=optimism_manager_connect_at_start,
            polygon_pos_manager_connect_at_start=polygon_pos_manager_connect_at_start,
            arbitrum_one_manager_connect_at_start=arbitrum_one_manager_connect_at_start,
            gnosis_manager_connect_at_start=gnosis_manager_connect_at_start,
            base_manager_connect_at_start=base_manager_connect_at_start,
            scroll_manager_connect_at_start=scroll_manager_connect_at_start,
            binance_sc_manager_connect_at_start=binance_sc_manager_connect_at_start,
            hyperliquid_manager_connect_at_start=hyperliquid_manager_connect_at_start,
            monad_manager_connect_at_start=monad_manager_connect_at_start,
            kusama_manager_connect_at_start=kusama_manager_connect_at_start,
            have_decoders=have_decoders,
            use_custom_database=use_custom_database,
            new_db_unlock_actions=new_db_unlock_actions,
            perform_upgrades_at_unlock=perform_upgrades_at_unlock,
            should_mock_settings=should_mock_settings,
        )
        vaultx.unlock_user(
            user=username,
            password=db_password,
            create_new=create_new,
            sync_approval='no',
            premium_credentials=None,
            resume_from_backup=False,
        )
        # unlock_user() initializes CachedSettings via vaultx.get_settings().
        # In tests this method can be mocked, so re-sync cache from the actual DB.
        with vaultx.data.db.conn.read_ctx() as cursor:
            CachedSettings().initialize(
                vaultx.data.db.get_settings(cursor, have_premium=vaultx.premium is not None),
            )

    vaultx.task_manager.should_schedule = True
    if historical_price_oracles_order is None:
        historical_price_oracles_order = (
            HistoricalPriceOracle.COINGECKO,
            HistoricalPriceOracle.DEFILLAMA,
            HistoricalPriceOracle.UNISWAPV3,
            HistoricalPriceOracle.UNISWAPV2,
        )
    PriceHistorian().set_oracles_order(historical_price_oracles_order)
    inquirer_inject_evm_managers_set_order(
        inquirer=Inquirer(),
        add_defi_oracles=False,
        current_price_oracles_order=current_price_oracles_order,
        evm_managers=[vaultx.chains_aggregator.ethereum],
    )
    # configure when task manager should run for tests
    vaultx.task_manager.max_tasks_num = max_tasks_num
    # by now DB probably has all default rpc nodes as populating rpc nodes is the default
    # but for tests we should respect the connect_at_start fixtures
    # also populate the nodes lists to wait for connection
    evm_nodes_wait = []
    for blockchain, connect_at_start, evm_manager in (
            (SupportedBlockchain.ETHEREUM, ethereum_manager_connect_at_start, vaultx.chains_aggregator.ethereum),  # noqa: E501
            (SupportedBlockchain.OPTIMISM, optimism_manager_connect_at_start, vaultx.chains_aggregator.optimism),  # noqa: E501
            (SupportedBlockchain.POLYGON_POS, polygon_pos_manager_connect_at_start, vaultx.chains_aggregator.polygon_pos),  # noqa: E501
            (SupportedBlockchain.ARBITRUM_ONE, arbitrum_one_manager_connect_at_start, vaultx.chains_aggregator.arbitrum_one),  # noqa: E501
            (SupportedBlockchain.GNOSIS, gnosis_manager_connect_at_start, vaultx.chains_aggregator.gnosis),  # noqa: E501
            (SupportedBlockchain.BASE, base_manager_connect_at_start, vaultx.chains_aggregator.base),  # noqa: E501
            (SupportedBlockchain.SCROLL, scroll_manager_connect_at_start, vaultx.chains_aggregator.scroll),  # noqa: E501
            (SupportedBlockchain.BINANCE_SC, binance_sc_manager_connect_at_start, vaultx.chains_aggregator.binance_sc),  # noqa: E501
            (SupportedBlockchain.HYPERLIQUID, hyperliquid_manager_connect_at_start, vaultx.chains_aggregator.hyperliquid),  # noqa: E501
            (SupportedBlockchain.MONAD, monad_manager_connect_at_start, vaultx.chains_aggregator.monad),  # noqa: E501
    ):
        actual_nodes = maybe_modify_rpc_nodes(vaultx.data.db, blockchain, connect_at_start)
        # since we are past evm inquirer initialization and we just wrote rpc nodes up we need to start the connection  # noqa: E501
        evm_manager.node_inquirer.maybe_connect_to_nodes(when_tracked_accounts=True)
        # Check if any connection tasks are pending to wait for
        if vaultx.greenlet_manager.has_task(_connect_task_prefix(evm_manager.node_inquirer.chain_name)):  # noqa: E501
            evm_nodes_wait.append((evm_manager.node_inquirer, actual_nodes))

    if start_with_valid_premium:
        vaultx.premium = vaultx_premium_object
        vaultx.premium.msg_aggregator = vaultx.msg_aggregator
        vaultx.premium_sync_manager.premium = vaultx.premium
        vaultx.chains_aggregator.premium = vaultx.premium
        # Add premium to all the modules
        for module_name in AVAILABLE_MODULES_MAP:
            module = vaultx.chains_aggregator.get_module(module_name)
            if module is not None:
                module.premium = vaultx.premium

    if legacy_messages_via_websockets is False:
        vaultx.msg_aggregator.vaultx_notifier = None

    # After unlocking when all objects are created we need to also include
    # customized fixtures that may have been set by the tests
    vaultx.chains_aggregator.accounts = blockchain_accounts

    maybe_mock_historical_price_queries(
        historian=PriceHistorian(),
        should_mock_price_queries=should_mock_price_queries,
        mocked_price_queries=mocked_price_queries,
        default_mock_value=default_mock_price_value,
    )

    for evm_inquirer, connect_at_start in evm_nodes_wait:
        wait_until_all_nodes_connected(
            evm_inquirer=evm_inquirer,
            connect_at_start=connect_at_start,
        )

    if len(vaultx.chains_aggregator.accounts.ksm) != 0:
        wait_until_all_substrate_nodes_connected(  # no connection would have been attempted if there are no accounts  # noqa: E501
            substrate_manager_connect_at_start=kusama_manager_connect_at_start,
            substrate_manager=vaultx.chains_aggregator.kusama,
        )

    if initialize_accounting_rules:
        # add information for accounting rules
        accountant = vaultx.accountant
        data_updater = VaultXDataUpdater(
            msg_aggregator=vaultx.msg_aggregator,
            user_db=vaultx.data.db,
        )

        if latest_accounting_rules_data is None:
            for version, jsonfile in latest_accounting_rules:
                data_updater.update_accounting_rules(
                    data=json.loads(jsonfile.read_text(encoding='utf-8'))['accounting_rules'],
                    version=version,
                )
        else:
            for version, rules in latest_accounting_rules_data:
                data_updater.update_accounting_rules(
                    data=rules,
                    version=version,
                )
        with accountant.db.conn.read_ctx() as cursor:
            db_settings = accountant.db.get_settings(cursor)

        for pot in accountant.pots:
            pot.reset(
                settings=db_settings,
                start_ts=Timestamp(0),
                end_ts=Timestamp(0),
                report_id=1,
            )


@pytest.fixture(name='uninitialized_vaultx')
def fixture_uninitialized_vaultx(cli_args, inquirer, asset_resolver, globaldb) -> Generator[VaultX, None, None]:  # noqa: E501  # pylint: disable=unused-argument
    """A vaultx instance that has only had __init__ run but is not unlocked

    Adding the inquirer fixture as a requirement to make sure that any mocking that
    happens at the inquirer level is reflected in the tests.

    For this to happen inquirer fixture must be initialized before VaultX so
    that the inquirer initialization in VaultX's __init__ uses the fixture's instance

    Adding the AssetResolver as a requirement so that the first initialization happens here
    """
    vaultx = VaultX(cli_args)
    with patch.object(Etherscan, 'detect_api_key_tier', return_value=None):
        yield vaultx
    vaultx.data.logout()


@pytest.fixture(name='mocked_proxies')
def fixture_mocked_proxies():
    return None


@pytest.fixture(name='vaultx_api_server')
def fixture_vaultx_api_server(
        uninitialized_vaultx,
        rest_api_port,
        start_with_logged_in_user,
        start_with_valid_premium,
        db_password,
        vaultx_premium_object,
        username,
        blockchain_accounts,
        include_etherscan_key,
        include_beaconchain_key,
        include_cryptocompare_key,
        include_blockscout_key,
        should_mock_price_queries,
        mocked_price_queries,
        ethereum_modules,
        db_settings,
        ignored_assets,
        tags,
        manually_tracked_balances,
        default_mock_price_value,
        ethereum_manager_connect_at_start,
        optimism_manager_connect_at_start,
        polygon_pos_manager_connect_at_start,
        arbitrum_one_manager_connect_at_start,
        gnosis_manager_connect_at_start,
        base_manager_connect_at_start,
        scroll_manager_connect_at_start,
        binance_sc_manager_connect_at_start,
        hyperliquid_manager_connect_at_start,
        monad_manager_connect_at_start,
        kusama_manager_connect_at_start,
        solana_nodes_connect_at_start,
        ksm_rpc_endpoint,
        max_tasks_num,
        legacy_messages_via_websockets,
        data_migration_version,
        use_custom_database,
        user_data_dir,
        perform_upgrades_at_unlock,
        new_db_unlock_actions,
        current_price_oracles_order,
        historical_price_oracles_order,
        network_mocking,
        mock_other_web3,
        ethereum_mock_data,
        optimism_mock_data,
        mocked_proxies,
        have_decoders,
        add_accounts_to_db,
        latest_accounting_rules,
        latest_accounting_rules_data,
        initialize_accounting_rules,
        should_mock_settings,
):
    """A partially mocked vaultx server instance"""

    api_server = create_api_server(
        vaultx=uninitialized_vaultx,
        rest_port_number=rest_api_port,
    )
    initialize_mock_vaultx_instance(
        vaultx=api_server.rest_api.vaultx,
        start_with_logged_in_user=start_with_logged_in_user,
        start_with_valid_premium=start_with_valid_premium,
        db_password=db_password,
        vaultx_premium_object=vaultx_premium_object,
        username=username,
        blockchain_accounts=blockchain_accounts,
        include_etherscan_key=include_etherscan_key,
        include_beaconchain_key=include_beaconchain_key,
        include_cryptocompare_key=include_cryptocompare_key,
        include_blockscout_key=include_blockscout_key,
        should_mock_price_queries=should_mock_price_queries,
        mocked_price_queries=mocked_price_queries,
        ethereum_modules=ethereum_modules,
        db_settings=db_settings,
        ignored_assets=ignored_assets,
        tags=tags,
        manually_tracked_balances=manually_tracked_balances,
        default_mock_price_value=default_mock_price_value,
        ethereum_manager_connect_at_start=ethereum_manager_connect_at_start,
        optimism_manager_connect_at_start=optimism_manager_connect_at_start,
        polygon_pos_manager_connect_at_start=polygon_pos_manager_connect_at_start,
        arbitrum_one_manager_connect_at_start=arbitrum_one_manager_connect_at_start,
        gnosis_manager_connect_at_start=gnosis_manager_connect_at_start,
        base_manager_connect_at_start=base_manager_connect_at_start,
        scroll_manager_connect_at_start=scroll_manager_connect_at_start,
        binance_sc_manager_connect_at_start=binance_sc_manager_connect_at_start,
        hyperliquid_manager_connect_at_start=hyperliquid_manager_connect_at_start,
        monad_manager_connect_at_start=monad_manager_connect_at_start,
        kusama_manager_connect_at_start=kusama_manager_connect_at_start,
        ksm_rpc_endpoint=ksm_rpc_endpoint,
        max_tasks_num=max_tasks_num,
        legacy_messages_via_websockets=legacy_messages_via_websockets,
        data_migration_version=data_migration_version,
        use_custom_database=use_custom_database,
        user_data_dir=user_data_dir,
        perform_upgrades_at_unlock=perform_upgrades_at_unlock,
        new_db_unlock_actions=new_db_unlock_actions,
        current_price_oracles_order=current_price_oracles_order,
        historical_price_oracles_order=historical_price_oracles_order,
        network_mocking=network_mocking,
        have_decoders=have_decoders,
        add_accounts_to_db=add_accounts_to_db,
        latest_accounting_rules=latest_accounting_rules,
        latest_accounting_rules_data=latest_accounting_rules_data,
        initialize_accounting_rules=initialize_accounting_rules,
        should_mock_settings=should_mock_settings,
    )
    with ExitStack() as stack:
        if start_with_logged_in_user is True:
            if network_mocking is True:
                if mock_other_web3:  # this allows only to match on ethereum only. To allow other chains we need to improve the logic since etherscan is the same object for all the chains  # noqa: E501
                    stack.enter_context(patch_etherscan_request(
                        etherscan=api_server.rest_api.vaultx.chains_aggregator.ethereum.node_inquirer.etherscan,
                        mock_data=ethereum_mock_data,
                    ))

                for evm_chain, connect_at_start, mock_data in (
                        ('ethereum', ethereum_manager_connect_at_start, ethereum_mock_data),
                        ('optimism', optimism_manager_connect_at_start, optimism_mock_data),
                        ('polygon_pos', [], {}),
                        ('arbitrum_one', [], {}),
                        ('scroll', [], {}),
                        ('gnosis', [], {}),
                        ('base', [], {}),
                        ('binance_sc', [], {}),
                        ('hyperliquid', [], {}),
                ):
                    maybe_mock_evm_inquirer(
                        should_mock=mock_other_web3,
                        parent_stack=stack,
                        evm_inquirer=getattr(api_server.rest_api.vaultx.chains_aggregator, evm_chain).node_inquirer,  # noqa: E501
                        manager_connect_at_start=connect_at_start,
                        mock_data=mock_data,
                    )

                patch_solana_inquirer_nodes(
                    stack=stack,
                    solana_inquirer=api_server.rest_api.vaultx.chains_aggregator.solana.node_inquirer,
                    solana_nodes_connect_at_start=solana_nodes_connect_at_start,
                )

            if mocked_proxies is not None:
                mock_proxies(stack, mocked_proxies)

            stack.enter_context(patch_decoder_reload_data())

        yield api_server

    api_server.stop()


@pytest.fixture
def vaultx_instance(
        uninitialized_vaultx,
        start_with_logged_in_user,
        start_with_valid_premium,
        db_password,
        vaultx_premium_object,
        username,
        blockchain_accounts,
        include_etherscan_key,
        include_beaconchain_key,
        include_cryptocompare_key,
        include_blockscout_key,
        should_mock_price_queries,
        mocked_price_queries,
        ethereum_modules,
        db_settings,
        ignored_assets,
        tags,
        manually_tracked_balances,
        default_mock_price_value,
        ethereum_manager_connect_at_start,
        optimism_manager_connect_at_start,
        polygon_pos_manager_connect_at_start,
        arbitrum_one_manager_connect_at_start,
        gnosis_manager_connect_at_start,
        base_manager_connect_at_start,
        scroll_manager_connect_at_start,
        binance_sc_manager_connect_at_start,
        hyperliquid_manager_connect_at_start,
        monad_manager_connect_at_start,
        kusama_manager_connect_at_start,
        ksm_rpc_endpoint,
        max_tasks_num,
        legacy_messages_via_websockets,
        data_migration_version,
        use_custom_database,
        user_data_dir,
        perform_upgrades_at_unlock,
        new_db_unlock_actions,
        current_price_oracles_order,
        network_mocking,
        have_decoders,
        add_accounts_to_db,
        latest_accounting_rules,
        latest_accounting_rules_data,
        initialize_accounting_rules,
) -> VaultX:
    """A partially mocked vaultx instance"""

    initialize_mock_vaultx_instance(
        vaultx=uninitialized_vaultx,
        start_with_logged_in_user=start_with_logged_in_user,
        start_with_valid_premium=start_with_valid_premium,
        db_password=db_password,
        vaultx_premium_object=vaultx_premium_object,
        username=username,
        blockchain_accounts=blockchain_accounts,
        include_etherscan_key=include_etherscan_key,
        include_beaconchain_key=include_beaconchain_key,
        include_cryptocompare_key=include_cryptocompare_key,
        include_blockscout_key=include_blockscout_key,
        should_mock_price_queries=should_mock_price_queries,
        mocked_price_queries=mocked_price_queries,
        ethereum_modules=ethereum_modules,
        db_settings=db_settings,
        ignored_assets=ignored_assets,
        tags=tags,
        manually_tracked_balances=manually_tracked_balances,
        default_mock_price_value=default_mock_price_value,
        ethereum_manager_connect_at_start=ethereum_manager_connect_at_start,
        optimism_manager_connect_at_start=optimism_manager_connect_at_start,
        polygon_pos_manager_connect_at_start=polygon_pos_manager_connect_at_start,
        arbitrum_one_manager_connect_at_start=arbitrum_one_manager_connect_at_start,
        gnosis_manager_connect_at_start=gnosis_manager_connect_at_start,
        base_manager_connect_at_start=base_manager_connect_at_start,
        scroll_manager_connect_at_start=scroll_manager_connect_at_start,
        binance_sc_manager_connect_at_start=binance_sc_manager_connect_at_start,
        hyperliquid_manager_connect_at_start=hyperliquid_manager_connect_at_start,
        monad_manager_connect_at_start=monad_manager_connect_at_start,
        kusama_manager_connect_at_start=kusama_manager_connect_at_start,
        ksm_rpc_endpoint=ksm_rpc_endpoint,
        max_tasks_num=max_tasks_num,
        legacy_messages_via_websockets=legacy_messages_via_websockets,
        data_migration_version=data_migration_version,
        use_custom_database=use_custom_database,
        user_data_dir=user_data_dir,
        perform_upgrades_at_unlock=perform_upgrades_at_unlock,
        new_db_unlock_actions=new_db_unlock_actions,
        current_price_oracles_order=current_price_oracles_order,
        network_mocking=network_mocking,
        have_decoders=have_decoders,
        add_accounts_to_db=add_accounts_to_db,
        latest_accounting_rules=latest_accounting_rules,
        latest_accounting_rules_data=latest_accounting_rules_data,
        initialize_accounting_rules=initialize_accounting_rules,
    )
    return uninitialized_vaultx


@pytest.fixture
def vaultx_api_server_with_exchanges(
        vaultx_api_server: APIServer,
        added_exchanges: list[Location],
        gemini_test_base_uri: str,
        gemini_sandbox_api_secret: bytes,
        gemini_sandbox_api_key: str,
        okx_api_key: str,
        okx_api_secret: bytes,
        okx_passphrase: str,
):
    """Adds mock exchange objects to the vaultx_server fixture"""
    exchanges = vaultx_api_server.rest_api.vaultx.exchange_manager.connected_exchanges
    vaultx = vaultx_api_server.rest_api.vaultx
    for exchange_location in added_exchanges:
        name = str(exchange_location)
        if exchange_location == Location.BINANCEUS:
            name = 'binance'
        create_fn = getattr(exchange_tests, f'create_test_{name}')
        passphrase = None
        kwargs: dict[str, Any] = {}
        if exchange_location in EXCHANGES_WITH_PASSPHRASE:
            passphrase = '123'
            kwargs['passphrase'] = passphrase
        if exchange_location == Location.GEMINI:
            kwargs['base_uri'] = gemini_test_base_uri
            kwargs['api_key'] = gemini_sandbox_api_key
            kwargs['api_secret'] = gemini_sandbox_api_secret
        if exchange_location == Location.OKX:
            kwargs['api_key'] = okx_api_key
            kwargs['secret'] = okx_api_secret
            kwargs['passphrase'] = okx_passphrase
        if exchange_location == Location.BINANCEUS:
            kwargs['location'] = Location.BINANCEUS
        if exchange_location == Location.COINBASEPRIME:
            kwargs['name'] = 'CoinbasePrime account'

        exchangeobj: ExchangeInterface = create_fn(
            database=vaultx.data.db,
            msg_aggregator=vaultx.msg_aggregator,
            **kwargs,
        )
        kraken_account_type = exchangeobj.account_type if exchange_location == Location.KRAKEN else None  # type: ignore  # noqa: E501
        exchanges[exchange_location] = [exchangeobj]
        vaultx.data.db.add_exchange(  # also add credentials in the DB
            name=exchangeobj.name,
            location=exchange_location,
            api_key=exchangeobj.api_key,
            api_secret=exchangeobj.secret if exchange_location not in EXCHANGES_WITHOUT_API_SECRET else None,  # noqa: E501
            passphrase=passphrase,
            kraken_account_type=kraken_account_type,
        )

    yield vaultx_api_server
    vaultx_api_server.stop()
