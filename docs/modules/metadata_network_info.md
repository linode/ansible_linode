# metadata_network_info

Get Metadata service network data for the current Linode.

- [Minimum Required Fields](#minimum-required-fields)
- [Examples](#examples)
- [Parameters](#parameters)
- [Return Values](#return-values)

## Minimum Required Fields
No Linode account API token is required. Run the module on the Linode whose metadata you need to retrieve.
The managed host requires Python 3.11 or later and `linode-metadata` 0.5.0 or later.

## Examples

```yaml
- name: Get networking metadata about the current Linode
  linode.cloud.metadata_network_info: {}
```


## Parameters

| Field     | Type | Required | Description                                                                  |
|-----------|------|----------|------------------------------------------------------------------------------|
| `timeout` | <center>`float`</center> | <center>Optional</center> | Maximum time in seconds to wait for each Metadata service request.  **(Default: `10.0`)** |
| `token_expiry_seconds` | <center>`int`</center> | <center>Optional</center> | Lifetime in seconds for the internally managed Metadata service token.  **(Default: `3600`)** |

## Return Values

- `network` - The returned Network Metadata.

    - Sample Response:
        ```json
        {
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
        }
        ```
    - See the [Linode Metadata service response documentation](https://techdocs.akamai.com/cloud-computing/docs/metadata-service-api) for a list of returned fields


