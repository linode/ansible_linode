from unittest.mock import MagicMock

import pytest
from ansible_collections.linode.cloud.plugins.module_utils import (
    linode_common_metadata,
)
from ansible_specdoc.objects import FieldType


def test_missing_metadata_dependency_is_reported(monkeypatch):
    module = linode_common_metadata.MetadataInfoModule(
        display_name="Test Metadata",
        description="Get test metadata.",
        client_method="get_network",
        result_field_name="network",
        result_type=FieldType.dict,
        examples=[],
        samples=[],
    )
    monkeypatch.setattr(linode_common_metadata, "HAS_METADATA", False)
    ansible_module = MagicMock()
    ansible_module.params = {}
    ansible_module.fail_json.side_effect = RuntimeError("module failed")
    monkeypatch.setattr(
        linode_common_metadata, "AnsibleModule", lambda **kwargs: ansible_module
    )

    with pytest.raises(RuntimeError, match="module failed"):
        module.run()

    message = ansible_module.fail_json.call_args.kwargs["msg"]
    assert "linode-metadata 0.5.0 or later" in message
    assert "Python 3.11 or later" in message
