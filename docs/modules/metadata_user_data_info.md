# metadata_user_data_info

Get decoded Metadata service user data for the current Linode. Use no_log on tasks that may expose sensitive values.

- [Minimum Required Fields](#minimum-required-fields)
- [Examples](#examples)
- [Parameters](#parameters)
- [Return Values](#return-values)

## Minimum Required Fields
No Linode account API token is required. Run the module on the Linode whose metadata you need to retrieve.
The managed host requires Python 3.11 or later and `linode-metadata` 0.5.0 or later.

## Examples

```yaml
- name: Get decoded user data for the current Linode
  linode.cloud.metadata_user_data_info: {}
  no_log: true
```


## Parameters

| Field     | Type | Required | Description                                                                  |
|-----------|------|----------|------------------------------------------------------------------------------|
| `timeout` | <center>`float`</center> | <center>Optional</center> | Maximum time in seconds to wait for each Metadata service request.  **(Default: `10.0`)** |
| `token_expiry_seconds` | <center>`int`</center> | <center>Optional</center> | Lifetime in seconds for the internally managed Metadata service token.  **(Default: `3600`)** |

## Return Values

- `user_data` - The returned User Data Metadata.

    - Sample Response:
        ```json
        "#cloud-config\npackage_update: true\npackages:\n  - nginx"
        ```
    - See the [Linode Metadata service response documentation](https://techdocs.akamai.com/cloud-computing/docs/metadata-service-api) for a list of returned fields


