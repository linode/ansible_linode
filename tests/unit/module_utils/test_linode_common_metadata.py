import base64
import gzip
import importlib
import json
from dataclasses import dataclass
from unittest.mock import MagicMock, patch

import httpx
import pytest
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_metadata import (
    MetadataInfoModule,
    MetadataModuleError,
    serialize_metadata,
)
from ansible_specdoc.objects import FieldType


@dataclass
class NestedResponse:
    value: int


@dataclass
class Response:
    item: NestedResponse
    items: list


def build_module(**kwargs):
    params = {
        "display_name": "Test Metadata",
        "description": "Get test metadata.",
        "client_method": "get_ssh_keys",
        "result_field_name": "instance",
        "result_type": FieldType.dict,
        "examples": ["- linode.cloud.metadata_test: {}"],
        "samples": ['{"id": 1}'],
    }
    params.update(kwargs)
    return MetadataInfoModule(**params)


def test_serialize_metadata_preserves_nested_values():
    result = serialize_metadata(
        Response(
            item=NestedResponse(value=1),
            items=[NestedResponse(value=2), None, "value"],
        )
    )

    assert result == {
        "item": {"value": 1},
        "items": [{"value": 2}, None, "value"],
    }


def test_serialize_metadata_rejects_unknown_types():
    with pytest.raises(TypeError, match="unsupported value type"):
        serialize_metadata(object())


def test_spec_has_no_account_api_token_and_supports_module_options():
    spec = build_module().spec

    assert "api_token" not in spec.ansible_spec
    assert spec.ansible_spec["timeout"]["default"] == 10.0
    assert spec.ansible_spec["token_expiry_seconds"]["default"] == 3600


@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.HttpxClient"
)
@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.MetadataClient"
)
def test_exec_module_queries_current_host_and_closes_client(
    metadata_client, httpx_client
):
    response = Response(NestedResponse(value=1), [])
    endpoint_client = MagicMock()
    endpoint_client.get_ssh_keys.return_value = response
    metadata_client.get_ssh_keys = MagicMock()
    metadata_client.return_value = endpoint_client

    result = build_module(required_paths=[("item", "value")]).exec_module(
        timeout=3.5,
        token_expiry_seconds=60,
    )

    httpx_client.assert_called_once_with(trust_env=False)
    metadata_client.assert_called_once_with(
        client=httpx_client.return_value,
        timeout=3.5,
        user_agent=(
            "ansible_linode (https://github.com/linode/ansible_linode)"
        ),
        managed_token_expiry_seconds=60,
    )
    endpoint_client.get_ssh_keys.assert_called_once_with()
    httpx_client.return_value.close.assert_called_once_with()
    assert result == {
        "changed": False,
        "instance": {"item": {"value": 1}, "items": []},
    }


@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.MetadataClient"
)
def test_exec_module_rejects_missing_client_method(metadata_client):
    del metadata_client.get_ssh_keys

    with pytest.raises(MetadataModuleError, match="does not support"):
        build_module().exec_module()


@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.HttpxClient"
)
@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.MetadataClient"
)
def test_exec_module_rejects_missing_response_fields(
    metadata_client, httpx_client
):
    endpoint_client = MagicMock()
    endpoint_client.get_ssh_keys.return_value = {"id": 1}
    metadata_client.get_ssh_keys = MagicMock()
    metadata_client.return_value = endpoint_client

    with pytest.raises(
        MetadataModuleError,
        match=r"expected fields.*image\.id",
    ):
        build_module(
            required_paths=[("image", "id")],
        ).exec_module()

    httpx_client.return_value.close.assert_called_once_with()


def test_validate_response_accepts_null_documented_values_and_empty_lists():
    module = build_module(
        required_paths=[
            ("image",),
            ("interfaces", "*", "id"),
            ("interfaces", "*", "vpc"),
        ]
    )

    module._validate_response({"image": None, "interfaces": []})


def test_validate_response_checks_each_list_item():
    module = build_module(
        required_paths=[("interfaces", "*", "vpc")],
    )

    with pytest.raises(MetadataModuleError, match=r"interfaces\[\]\.vpc"):
        module._validate_response({"interfaces": [{"vpc": None}, {"id": 123}]})


@pytest.mark.parametrize(
    ("module_name", "client_method", "result_field"),
    [
        ("metadata_instance_info", "get_instance", "instance"),
        ("metadata_network_info", "get_network", "network"),
        ("metadata_ssh_keys_info", "get_ssh_keys", "ssh_keys"),
        ("metadata_user_data_info", "get_user_data", "user_data"),
        (
            "metadata_maintenance_events_info",
            "get_maintenance_events",
            "maintenance_events",
        ),
    ],
)
def test_metadata_modules_expose_one_endpoint(
    module_name, client_method, result_field
):
    module = importlib.import_module(
        f"ansible_collections.linode.cloud.plugins.modules.{module_name}"
    )

    assert module.module.client_method == client_method
    assert result_field in module.SPECDOC_META.return_values
    assert "api_token" not in module.SPECDOC_META.ansible_spec


@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.HttpxClient"
)
@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.MetadataClient"
)
def test_user_data_preserves_empty_decoded_response(
    metadata_client, httpx_client
):
    endpoint_client = MagicMock()
    endpoint_client.get_user_data.return_value = ""
    metadata_client.get_user_data = MagicMock()
    metadata_client.return_value = endpoint_client

    result = build_module(
        client_method="get_user_data",
        result_field_name="user_data",
        result_type=FieldType.string,
    ).exec_module()

    assert result == {"changed": False, "user_data": ""}


@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.HttpxClient"
)
@patch(
    "ansible_collections.linode.cloud.plugins.module_utils."
    "linode_common_metadata.MetadataClient"
)
def test_user_data_rejects_unexpected_null_response(
    metadata_client, httpx_client
):
    endpoint_client = MagicMock()
    endpoint_client.get_user_data.return_value = None
    metadata_client.get_user_data = MagicMock()
    metadata_client.return_value = endpoint_client

    with pytest.raises(MetadataModuleError, match="invalid"):
        build_module(
            client_method="get_user_data",
            result_field_name="user_data",
            result_type=FieldType.string,
        ).exec_module()


@pytest.mark.parametrize(
    ("option", "value"),
    [
        ("timeout", 0),
        ("token_expiry_seconds", -1),
    ],
)
def test_exec_module_rejects_non_positive_time_values(option, value):
    with pytest.raises(MetadataModuleError, match="greater than zero"):
        build_module().exec_module(**{option: value})


@pytest.mark.parametrize(
    ("name", "path", "payload", "result_field"),
    [
        (
            "metadata_instance_info",
            "/v1/instance",
            {
                "id": 123,
                "host_uuid": "host",
                "label": "example",
                "region": "us-ord",
                "tags": [],
                "type": "g6-standard-1",
                "specs": {
                    "vcpus": 1,
                    "memory": 2048,
                    "disk": 51200,
                    "transfer": 1000,
                    "gpus": 0,
                },
                "backups": {"enabled": False, "status": None},
                "account_euuid": "account",
                "image": {"id": "linode/ubuntu24.04", "label": "Ubuntu"},
            },
            "instance",
        ),
        (
            "metadata_network_info",
            "/v1/network",
            {
                "interfaces": [
                    {
                        "id": 5,
                        "purpose": "vpc",
                        "label": None,
                        "ipam_address": None,
                        "vpc": {
                            "id": 1,
                            "label": "vpc",
                            "subnet": {
                                "id": 2,
                                "label": "subnet",
                                "ipv4": None,
                                "ipv6": None,
                            },
                        },
                    }
                ],
                "ipv4": {"public": [], "private": [], "shared": [], "vpc": []},
                "ipv6": {
                    "slaac": None,
                    "link_local": None,
                    "ranges": [],
                    "shared_ranges": [],
                    "vpc": [],
                },
            },
            "network",
        ),
        (
            "metadata_ssh_keys_info",
            "/v1/ssh-keys",
            {"users": {"root": ["ssh-ed25519 example"]}},
            "ssh_keys",
        ),
        (
            "metadata_maintenance_events_info",
            "/v1/maintenance/events",
            {"data": [], "page": 1, "pages": 1, "results": 0},
            "maintenance_events",
        ),
    ],
)
def test_real_client_endpoint_and_token_flow(
    monkeypatch, name, path, payload, result_field
):
    requests = []

    def handle(request):
        requests.append(request)
        if request.url.path == "/v1/token":
            assert request.method == "PUT"
            assert request.headers["Metadata-Token-Expiry-Seconds"] == "60"
            return httpx.Response(200, text="metadata-token")
        assert request.method == "GET"
        assert request.url.path == path
        assert request.headers["Metadata-Token"] == "metadata-token"
        return httpx.Response(200, json=payload)

    from ansible_collections.linode.cloud.plugins.module_utils import (
        linode_common_metadata,
    )

    monkeypatch.setattr(
        linode_common_metadata,
        "HttpxClient",
        lambda **kwargs: httpx.Client(transport=httpx.MockTransport(handle)),
    )
    module = importlib.import_module(
        f"ansible_collections.linode.cloud.plugins.modules.{name}"
    )
    result = module.module.exec_module(token_expiry_seconds=60)

    assert result == {"changed": False, result_field: payload}
    assert len(requests) == 2
    json.dumps(result)


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        (b"", ""),
        (base64.b64encode(b"hello"), "hello"),
        (base64.b64encode(gzip.compress(b"hello", mtime=0)), "hello"),
    ],
)
def test_real_client_decodes_user_data(monkeypatch, body, expected):
    def handle(request):
        if request.url.path == "/v1/token":
            return httpx.Response(200, text="metadata-token")
        assert request.url.path == "/v1/user-data"
        return httpx.Response(200, content=body)

    from ansible_collections.linode.cloud.plugins.module_utils import (
        linode_common_metadata,
    )
    from ansible_collections.linode.cloud.plugins.modules import (
        metadata_user_data_info,
    )

    monkeypatch.setattr(
        linode_common_metadata,
        "HttpxClient",
        lambda **kwargs: httpx.Client(transport=httpx.MockTransport(handle)),
    )
    assert metadata_user_data_info.module.exec_module() == {
        "changed": False,
        "user_data": expected,
    }


def test_missing_dependency_is_reported(monkeypatch):
    from ansible_collections.linode.cloud.plugins.module_utils import (
        linode_common_metadata,
    )

    monkeypatch.setattr(linode_common_metadata, "HAS_METADATA", False)
    with pytest.raises(MetadataModuleError, match="linode-metadata"):
        build_module().exec_module()


def test_check_mode_executes_without_account_token(monkeypatch):
    from ansible_collections.linode.cloud.plugins.module_utils import (
        linode_common_metadata,
    )

    ansible_module = MagicMock()
    ansible_module.params = {"timeout": 10.0, "token_expiry_seconds": 3600}
    ansible_factory = MagicMock(return_value=ansible_module)
    monkeypatch.setattr(
        linode_common_metadata, "AnsibleModule", ansible_factory
    )
    module = build_module()
    monkeypatch.setattr(
        module,
        "exec_module",
        lambda **kwargs: {"changed": False, "instance": {}},
    )

    module.run()

    assert ansible_factory.call_args.kwargs["supports_check_mode"] is True
    assert "api_token" not in ansible_factory.call_args.kwargs["argument_spec"]
    ansible_module.exit_json.assert_called_once_with(changed=False, instance={})


def test_api_error_does_not_expose_service_response(monkeypatch):
    from ansible_collections.linode.cloud.plugins.module_utils import (
        linode_common_metadata,
    )
    from linode_metadata.objects.error import ApiError

    ansible_module = MagicMock()
    ansible_module.params = {}
    ansible_module.fail_json.side_effect = RuntimeError("module failed")
    monkeypatch.setattr(
        linode_common_metadata, "AnsibleModule", lambda **kwargs: ansible_module
    )
    module = build_module()

    def fail(**kwargs):
        raise ApiError("sensitive response content", status=401)

    monkeypatch.setattr(module, "exec_module", fail)
    with pytest.raises(RuntimeError, match="module failed"):
        module.run()

    msg = ansible_module.fail_json.call_args.kwargs["msg"]
    assert "401" in msg
    assert "sensitive response content" not in msg
