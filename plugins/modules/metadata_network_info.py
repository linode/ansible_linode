#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Get Metadata service network information for the current Linode."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    metadata_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_metadata import (
    MetadataInfoModule,
)
from ansible_specdoc.objects import FieldType

module = MetadataInfoModule(
    display_name="Network Metadata",
    description="Get Metadata service network data for the current Linode.",
    client_method="get_network",
    result_field_name="network",
    result_type=FieldType.dict,
    examples=docs.metadata_network_examples,
    samples=docs.result_metadata_network_samples,
    required_paths=[
        ("interfaces", "*", "id"),
        ("interfaces", "*", "vpc"),
        ("ipv4", "vpc"),
        ("ipv6", "vpc"),
    ],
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
