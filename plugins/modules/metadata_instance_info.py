#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Get Metadata service information about the current Linode."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    metadata_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_metadata import (
    MetadataInfoModule,
)
from ansible_specdoc.objects import FieldType

module = MetadataInfoModule(
    display_name="Instance Metadata",
    description="Get Metadata service instance data for the current Linode.",
    client_method="get_instance",
    result_field_name="instance",
    result_type=FieldType.dict,
    examples=docs.metadata_instance_examples,
    samples=docs.result_metadata_instance_samples,
    required_paths=[
        ("id",),
        ("host_uuid",),
        ("account_euuid",),
        ("image",),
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
