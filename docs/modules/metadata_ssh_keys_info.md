# metadata_ssh_keys_info

Get Metadata service SSH key data for the current Linode.

- [Minimum Required Fields](#minimum-required-fields)
- [Examples](#examples)
- [Parameters](#parameters)
- [Return Values](#return-values)

## Minimum Required Fields
No Linode account API token is required. Run the module on the Linode whose metadata you need to retrieve.
The managed host requires Python 3.11 or later and `linode-metadata` 0.5.0 or later.

## Examples

```yaml
- name: Get SSH key metadata about the current Linode
  linode.cloud.metadata_ssh_keys_info: {}
```


## Parameters

| Field     | Type | Required | Description                                                                  |
|-----------|------|----------|------------------------------------------------------------------------------|
| `timeout` | <center>`float`</center> | <center>Optional</center> | Maximum time in seconds to wait for each Metadata service request.  **(Default: `10.0`)** |
| `token_expiry_seconds` | <center>`int`</center> | <center>Optional</center> | Lifetime in seconds for the internally managed Metadata service token.  **(Default: `3600`)** |

## Return Values

- `ssh_keys` - The returned SSH Key Metadata.

    - Sample Response:
        ```json
        {
          "users": {
            "root": [
              "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAEXAMPLE example"
            ]
          }
        }
        ```
    - See the [Linode Metadata service response documentation](https://techdocs.akamai.com/cloud-computing/docs/metadata-service-api) for a list of returned fields


