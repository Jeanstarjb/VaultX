import sys

from vaultx.usage_analytics import create_usage_analytics
from vaultx.utils.misc import get_system_spec


def test_create_usage_analytics(data_dir):
    analytics = create_usage_analytics(data_dir)

    assert 'system_os' in analytics
    assert 'system_release' in analytics
    assert 'system_version' in analytics
    assert analytics['vaultx_version'] == get_system_spec()['vaultx']
    if sys.platform != 'darwin':
        assert analytics['city'] == 'unknown'
    else:
        assert analytics['country'] is not None
        assert analytics['city'] is not None
