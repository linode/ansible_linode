# metadata_instance_info

Get Metadata service instance data for the current Linode.

- [Minimum Required Fields](#minimum-required-fields)
- [Examples](#examples)
- [Parameters](#parameters)
- [Return Values](#return-values)

## Minimum Required Fields
No Linode account API token is required. Run the module on the Linode whose metadata you need to retrieve.
The managed host requires Python 3.11 or later and `linode-metadata` 0.5.0 or later.

## Examples

```yaml
- name: Get metadata about the current Linode
  linode.cloud.metadata_instance_info: {}
```


## Parameters

| Field     | Type | Required | Description                                                                  |
|-----------|------|----------|------------------------------------------------------------------------------|
| `timeout` | <center>`float`</center> | <center>Optional</center> | Maximum time in seconds to wait for each Metadata service request.  **(Default: `10.0`)** |
| `token_expiry_seconds` | <center>`int`</center> | <center>Optional</center> | Lifetime in seconds for the internally managed Metadata service token.  **(Default: `3600`)** |

## Return Values

- `instance` - The returned Instance Metadata.

    - Sample Response:
        ```json
        {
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
        }
        ```
    - See the [Linode Metadata service response documentation](https://techdocs.akamai.com/cloud-computing/docs/metadata-service-api) for a list of returned fields


