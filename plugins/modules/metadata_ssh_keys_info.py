#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Get Metadata service SSH key information for the current Linode."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    metadata_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_metadata import (
    MetadataInfoModule,
)
from ansible_specdoc.objects import FieldType

module = MetadataInfoModule(
    display_name="SSH Key Metadata",
    description="Get Metadata service SSH key data for the current Linode.",
    client_method="get_ssh_keys",
    result_field_name="ssh_keys",
    result_type=FieldType.dict,
    examples=docs.metadata_ssh_keys_examples,
    samples=docs.result_metadata_ssh_keys_samples,
    required_paths=[("users",)],
)

SPECDOC_META = module.spec

DOCUMENTATION = r"""
"""
EXAMPLES = r"""
"""
RETURN = r"""
"""

if __name__ == "__main__":
    module.run()
