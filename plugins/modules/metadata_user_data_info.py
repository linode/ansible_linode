#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Get decoded Metadata service user data for the current Linode."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    metadata_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_metadata import (
    MetadataInfoModule,
)
from ansible_specdoc.objects import FieldType

module = MetadataInfoModule(
    display_name="User Data Metadata",
    description=(
        "Get decoded Metadata service user data for the current Linode. "
        "Use no_log on tasks that may expose sensitive values."
    ),
    client_method="get_user_data",
    result_field_name="user_data",
    result_type=FieldType.string,
    examples=docs.metadata_user_data_examples,
    samples=docs.result_metadata_user_data_samples,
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
