from types import SimpleNamespace
from unittest.mock import patch

import pytest
from ansible_collections.linode.cloud.plugins.inventory.instance import (
    COLLECTION_USER_AGENT,
    InventoryModule,
)


@pytest.mark.parametrize(
    ("api_url", "api_version", "expected_base_url"),
    [
        (
            "https://api.linode.com/",
            "v4",
            "https://api.linode.com/v4",
        ),
        (
            "https://api.devcloud.linode.com",
            "v4beta",
            "https://api.devcloud.linode.com/v4beta",
        ),
    ],
)
def test_build_client_uses_connection_options(
    api_url, api_version, expected_base_url
):
    plugin = InventoryModule()
    options = {
        "api_token": "test-token",
        "api_url": api_url,
        "api_version": api_version,
        "ua_prefix": "inventory-test",
        "ca_path": "/path/to/ca.pem",
    }
    plugin.get_option = lambda name: options[name]
    plugin.templar = SimpleNamespace(is_template=lambda value: False)

    with patch(
        "ansible_collections.linode.cloud.plugins.inventory.instance.LinodeClient"
    ) as linode_client:
        plugin._build_client()

    linode_client.assert_called_once_with(
        "test-token",
        base_url=expected_base_url,
        user_agent=f"inventory-test  {COLLECTION_USER_AGENT}",
        ca_path="/path/to/ca.pem",
    )


def test_build_client_preserves_default_connection_settings():
    plugin = InventoryModule()
    options = {
        "api_token": "test-token",
        "api_url": "https://api.linode.com/",
        "api_version": "v4",
        "ua_prefix": None,
        "ca_path": None,
    }
    plugin.get_option = lambda name: options[name]
    plugin.templar = SimpleNamespace(is_template=lambda value: False)

    with patch(
        "ansible_collections.linode.cloud.plugins.inventory.instance.LinodeClient"
    ) as linode_client:
        plugin._build_client()

    linode_client.assert_called_once_with(
        "test-token",
        base_url="https://api.linode.com/v4",
        user_agent=COLLECTION_USER_AGENT,
        ca_path=None,
    )
