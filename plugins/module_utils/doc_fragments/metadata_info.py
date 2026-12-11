"""Documentation fragments for Linode Metadata service info modules."""

metadata_instance_examples = ["""
- name: Get metadata about the current Linode
  linode.cloud.metadata_instance_info: {}"""]

metadata_network_examples = ["""
- name: Get networking metadata about the current Linode
  linode.cloud.metadata_network_info: {}"""]

metadata_ssh_keys_examples = ["""
- name: Get SSH key metadata about the current Linode
  linode.cloud.metadata_ssh_keys_info: {}"""]

metadata_user_data_examples = ["""
- name: Get decoded user data for the current Linode
  linode.cloud.metadata_user_data_info: {}
  no_log: true"""]

metadata_maintenance_events_examples = ["""
- name: Get maintenance events for the current Linode
  linode.cloud.metadata_maintenance_events_info: {}"""]

result_metadata_instance_samples = ["""{
  "id": 123,
  "host_uuid": "example-host-uuid",
  "label": "example-linode",
  "region": "us-ord",
  "tags": ["production"],
  "type": "g6-standard-2",
  "specs": {
    "vcpus": 2,
    "disk": 81920,
    "memory": 4096,
    "transfer": 4000,
    "gpus": 0
  },
  "backups": {
    "enabled": true,
    "status": "completed"
  },
  "account_euuid": "00000000-0000-4000-8000-000000000000",
  "image": {
    "id": "linode/ubuntu24.04",
    "label": "Ubuntu 24.04 LTS"
  }
}"""]

result_metadata_network_samples = ["""{
  "interfaces": [
    {
      "id": 1234,
      "purpose": "public",
      "label": null,
      "ipam_address": null,
      "vpc": null
    }
  ],
  "ipv4": {
    "public": ["192.0.2.1/32"],
    "private": [],
    "shared": [],
    "vpc": []
  },
  "ipv6": {
    "slaac": "2001:db8::1/128",
    "link_local": "fe80::1/128",
    "ranges": [],
    "shared_ranges": [],
    "vpc": []
  }
}"""]

result_metadata_ssh_keys_samples = ["""{
  "users": {
    "root": [
      "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAEXAMPLE example"
    ]
  }
}"""]

result_metadata_user_data_samples = [
    '''"#cloud-config\\npackage_update: true\\npackages:\\n  - nginx"'''
]

result_metadata_maintenance_events_samples = ["""{
  "data": [],
  "page": 1,
  "pages": 1,
  "results": 0
}"""]
