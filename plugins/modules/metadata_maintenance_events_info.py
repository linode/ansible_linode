#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Get Metadata service maintenance events for the current Linode."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    metadata_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_metadata import (
    MetadataInfoModule,
)
from ansible_specdoc.objects import FieldType

module = MetadataInfoModule(
    display_name="Maintenance Events Metadata",
    description=(
        "Get Metadata service maintenance events for the current Linode."
    ),
    client_method="get_maintenance_events",
    result_field_name="maintenance_events",
    result_type=FieldType.dict,
    examples=docs.metadata_maintenance_events_examples,
    samples=docs.result_metadata_maintenance_events_samples,
    required_paths=[("data",), ("page",), ("pages",), ("results",)],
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
