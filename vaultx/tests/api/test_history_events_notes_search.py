"""Tests for history events notes search functionality"""
from typing import TYPE_CHECKING

import requests

from vaultx.constants.assets import A_ETH, A_USD
from vaultx.db.history_events import DBHistoryEvents
from vaultx.fval import FVal
from vaultx.history.events.structures.base import HistoryEvent
from vaultx.history.events.structures.types import HistoryEventSubType, HistoryEventType
from vaultx.tests.utils.api import (
    api_url_for,
    assert_proper_response_with_result,
)
from vaultx.types import Location, TimestampMS

if TYPE_CHECKING:
    from vaultx.api.server import APIServer


def test_history_events_search_by_notes(
        vaultx_api_server: 'APIServer',
) -> None:
    """Test searching history events by notes substring"""
    vaultx = vaultx_api_server.rest_api.vaultx

    # Create test events with different notes
    events = [
        HistoryEvent(
            group_identifier='event1',
            sequence_index=0,
            timestamp=TimestampMS(1000),
            location=Location.BINANCE,
            asset=A_ETH,
            amount=FVal('1.5'),
            notes='Bought ETH on Binance exchange',
            event_type=HistoryEventType.TRADE,
            event_subtype=HistoryEventSubType.SPEND,
        ), HistoryEvent(
            group_identifier='event2',
            sequence_index=0,
            timestamp=TimestampMS(2000),
            location=Location.KRAKEN,
            asset=A_USD,
            amount=FVal('100'),
            notes='Deposited USD to Kraken',
            event_type=HistoryEventType.DEPOSIT,
            event_subtype=HistoryEventSubType.DEPOSIT_ASSET,
        ), HistoryEvent(
            group_identifier='event3',
            sequence_index=0,
            timestamp=TimestampMS(3000),
            location=Location.COINBASE,
            asset=A_ETH,
            amount=FVal('0.5'),
            notes='Transferred ETH from Coinbase to cold wallet',
            event_type=HistoryEventType.WITHDRAWAL,
            event_subtype=HistoryEventSubType.REMOVE_ASSET,
        ), HistoryEvent(
            group_identifier='event4',
            sequence_index=0,
            timestamp=TimestampMS(4000),
            location=Location.EXTERNAL,
            asset=A_ETH,
            amount=FVal('2.0'),
            notes='Custom event for ETH staking rewards',
            event_type=HistoryEventType.STAKING,
            event_subtype=HistoryEventSubType.REWARD,
        ),
    ]

    # Add events to database
    dbevents = DBHistoryEvents(vaultx.data.db)
    with vaultx.data.db.user_write() as write_cursor:
        dbevents.add_history_events(write_cursor, events)

    # Test 1: Search for "ETH" in notes
    response = requests.post(
        api_url_for(
            vaultx_api_server,
            'historyeventresource',
        ),
        json={'notes_substring': 'ETH'},
    )
    result = assert_proper_response_with_result(response, vaultx_api_server)

    # Should find events 1, 3, and 4
    assert result['entries_found'] == 3
    found_identifiers = {entry['entry']['group_identifier'] for entry in result['entries']}
    assert found_identifiers == {'event1', 'event3', 'event4'}

    # Test 2: Search for "exchange" in notes (case insensitive)
    response = requests.post(
        api_url_for(
            vaultx_api_server,
            'historyeventresource',
        ),
        json={'notes_substring': 'exchange'},
    )
    result = assert_proper_response_with_result(response, vaultx_api_server)

    # Should find event 1 only
    assert result['entries_found'] == 1
    assert result['entries'][0]['entry']['group_identifier'] == 'event1'

    # Test 3: Search for "Custom" in notes
    response = requests.post(
        api_url_for(
            vaultx_api_server,
            'historyeventresource',
        ),
        json={'notes_substring': 'Custom'},
    )
    result = assert_proper_response_with_result(response, vaultx_api_server)

    # Should find event 4 only
    assert result['entries_found'] == 1
    assert result['entries'][0]['entry']['group_identifier'] == 'event4'

    # Test 4: Search for non-existent substring
    response = requests.post(
        api_url_for(
            vaultx_api_server,
            'historyeventresource',
        ),
        json={'notes_substring': 'nonexistent'},
    )
    result = assert_proper_response_with_result(response, vaultx_api_server)

    # Should find no events
    assert result['entries_found'] == 0
    assert result['entries'] == []


def test_history_events_combined_filters(
        vaultx_api_server: 'APIServer',
) -> None:
    """Test combining notes search with other filters"""
    vaultx = vaultx_api_server.rest_api.vaultx

    # Create test events
    events = [
        HistoryEvent(
            group_identifier='eth_event_1',
            sequence_index=0,
            timestamp=TimestampMS(1000),
            location=Location.BINANCE,
            asset=A_ETH,
            amount=FVal('1.0'),
            notes='Bought ETH on Binance',
            event_type=HistoryEventType.TRADE,
            event_subtype=HistoryEventSubType.SPEND,
        ), HistoryEvent(
            group_identifier='eth_event_2',
            sequence_index=0,
            timestamp=TimestampMS(2000),
            location=Location.KRAKEN,
            asset=A_ETH,
            amount=FVal('2.0'),
            notes='Bought ETH on Kraken',
            event_type=HistoryEventType.TRADE,
            event_subtype=HistoryEventSubType.SPEND,
        ), HistoryEvent(
            group_identifier='usd_event',
            sequence_index=0,
            timestamp=TimestampMS(3000),
            location=Location.BINANCE,
            asset=A_USD,
            amount=FVal('100'),
            notes='Deposited USD on Binance',
            event_type=HistoryEventType.DEPOSIT,
            event_subtype=HistoryEventSubType.DEPOSIT_ASSET,
        ),
    ]

    # Add events to database
    dbevents = DBHistoryEvents(vaultx.data.db)
    with vaultx.data.db.user_write() as write_cursor:
        dbevents.add_history_events(write_cursor, events)

    # Test: Search for "ETH" in notes AND filter by Binance location
    response = requests.post(
        api_url_for(
            vaultx_api_server,
            'historyeventresource',
        ),
        json={
            'notes_substring': 'ETH',
            'location': 'binance',
        },
    )
    result = assert_proper_response_with_result(response, vaultx_api_server)

    # Should find only the ETH event from Binance
    assert result['entries_found'] == 1
    assert result['entries'][0]['entry']['group_identifier'] == 'eth_event_1'
    assert result['entries'][0]['entry']['location'] == 'binance'
