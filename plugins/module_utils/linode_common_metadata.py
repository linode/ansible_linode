#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Shared support for Linode Metadata service info modules."""

import math
from dataclasses import fields, is_dataclass
from gzip import BadGzipFile
from typing import Any, Dict, Iterable, Optional, Tuple

from ansible.module_utils.basic import AnsibleModule, missing_required_lib
from ansible_collections.linode.cloud.plugins.module_utils.linode_docs import (
    global_authors,
)
from ansible_specdoc.objects import (
    FieldType,
    SpecDocMeta,
    SpecField,
    SpecReturnValue,
)

try:
    from httpx import Client as HttpxClient
    from httpx import HTTPError
    from linode_metadata import MetadataClient
    from linode_metadata.objects.error import ApiError, ApiTimeoutError
    from linode_metadata.objects.instance import InstanceResponse
    from linode_metadata.objects.networking import (
        Interfaces,
        IPv4Networking,
        IPv6Networking,
    )

    HAS_METADATA = True
except ImportError:
    HAS_METADATA = False

METADATA_DOCS_URL = (
    "https://techdocs.akamai.com/cloud-computing/docs/metadata-service-api"
)
METADATA_REQUIREMENTS = [
    "python >= 3.11",
    "linode-metadata >= 0.5.0",
]
COLLECTION_USER_AGENT = (
    "ansible_linode (https://github.com/linode/ansible_linode)"
)


class MetadataModuleError(RuntimeError):
    """An error that should be reported as an Ansible module failure."""


def serialize_metadata(value: Any) -> Any:
    """Convert metadata SDK response objects into Ansible-safe values."""

    if is_dataclass(value):
        return {
            item.name: serialize_metadata(getattr(value, item.name))
            for item in fields(value)
        }

    if isinstance(value, dict):
        return {key: serialize_metadata(item) for key, item in value.items()}

    if isinstance(value, (list, tuple)):
        return [serialize_metadata(item) for item in value]

    if value is None or isinstance(value, (bool, int, float, str)):
        return value

    raise TypeError(
        f"Metadata response contains unsupported value type "
        f"{type(value).__name__}"
    )


class MetadataInfoModule:
    """Declarative base for a single Metadata service endpoint."""

    def __init__(
        self,
        *,
        display_name: str,
        description: str,
        client_method: str,
        result_field_name: str,
        result_type: FieldType,
        examples: Iterable[str],
        samples: Iterable[str],
        required_paths: Optional[Iterable[Tuple[str, ...]]] = None,
    ) -> None:
        self.display_name = display_name
        self.description = description
        self.client_method = client_method
        self.result_field_name = result_field_name
        self.result_type = result_type
        self.examples = list(examples)
        self.samples = list(samples)
        self.required_paths = list(required_paths or [])

    @property
    def spec(self) -> SpecDocMeta:
        """Build the ansible-specdoc metadata."""

        return SpecDocMeta(
            description=[self.description],
            requirements=METADATA_REQUIREMENTS,
            author=global_authors,
            options={
                "timeout": SpecField(
                    type=FieldType.float,
                    default=10.0,
                    description=[
                        "Maximum time in seconds to wait for each Metadata "
                        "service request."
                    ],
                ),
                "token_expiry_seconds": SpecField(
                    type=FieldType.integer,
                    default=3600,
                    description=[
                        "Lifetime in seconds for the internally managed "
                        "Metadata service token."
                    ],
                ),
            },
            examples=self.examples,
            return_values={
                self.result_field_name: SpecReturnValue(
                    description=f"The returned {self.display_name}.",
                    docs_url=METADATA_DOCS_URL,
                    type=self.result_type,
                    sample=self.samples,
                )
            },
        )

    @staticmethod
    def _path_exists(value: Any, path: Tuple[str, ...]) -> bool:
        if not path:
            return True

        component, remaining = path[0], path[1:]
        if component == "*":
            if not isinstance(value, list):
                return False
            return all(
                MetadataInfoModule._path_exists(item, remaining)
                for item in value
            )

        if not isinstance(value, dict) or component not in value:
            return False

        return MetadataInfoModule._path_exists(value[component], remaining)

    def _validate_response(self, value: Any) -> None:
        missing_paths = [
            path
            for path in self.required_paths
            if not self._path_exists(value, path)
        ]
        if missing_paths:
            formatted_paths = ", ".join(
                ".".join(path).replace(".*", "[]") for path in missing_paths
            )
            raise MetadataModuleError(
                "The installed linode-metadata client did not return the "
                f"expected fields for {self.display_name}: {formatted_paths}. "
                "Upgrade to a client release that supports the documented "
                "Metadata service response."
            )

    def exec_module(self, **kwargs: Any) -> Dict[str, Any]:
        """Retrieve and validate one Metadata service response."""

        if not HAS_METADATA:
            raise MetadataModuleError(
                missing_required_lib(
                    "linode-metadata",
                    reason=(
                        "to query the Linode Metadata service; these modules "
                        "require Python 3.11 or later and linode-metadata "
                        "0.5.0 or later"
                    ),
                )
            )

        method = getattr(MetadataClient, self.client_method, None)
        if method is None:
            raise MetadataModuleError(
                f"The installed linode-metadata client does not support "
                f"{self.client_method}. Upgrade to a client release that "
                f"supports {self.display_name}."
            )

        schemas = {
            "get_instance": ((InstanceResponse, ("account_euuid", "image")),),
            "get_network": (
                (Interfaces, ("id", "vpc")),
                (IPv4Networking, ("vpc",)),
                (IPv6Networking, ("vpc",)),
            ),
        }
        for model, required_fields in schemas.get(self.client_method, ()):
            available_fields = {field.name for field in fields(model)}
            if not set(required_fields).issubset(available_fields):
                raise MetadataModuleError(
                    "The installed linode-metadata client does not support "
                    f"the documented {self.display_name} fields. Upgrade to "
                    "a client release with expanded metadata support."
                )

        timeout = kwargs.get("timeout", 10.0)
        token_expiry_seconds = kwargs.get("token_expiry_seconds", 3600)
        if not math.isfinite(timeout) or timeout <= 0:
            raise MetadataModuleError("timeout must be greater than zero")
        if token_expiry_seconds <= 0:
            raise MetadataModuleError(
                "token_expiry_seconds must be greater than zero"
            )

        http_client = HttpxClient(trust_env=False)
        try:
            client = MetadataClient(
                client=http_client,
                timeout=timeout,
                user_agent=COLLECTION_USER_AGENT,
                managed_token_expiry_seconds=token_expiry_seconds,
            )
            result = getattr(client, self.client_method)()
        finally:
            http_client.close()

        serialized = serialize_metadata(result)
        expected_type = str if self.result_type == FieldType.string else dict
        if not isinstance(serialized, expected_type):
            raise MetadataModuleError(
                f"The Metadata service returned an invalid "
                f"{self.display_name} response."
            )
        self._validate_response(serialized)

        return {
            "changed": False,
            self.result_field_name: serialized,
        }

    def run(self) -> None:
        """Run the endpoint-specific Ansible module."""

        ansible_module = AnsibleModule(
            argument_spec=self.spec.ansible_spec,
            supports_check_mode=True,
        )

        try:
            result = self.exec_module(**ansible_module.params)
        except MetadataModuleError as exception:
            ansible_module.fail_json(msg=str(exception))
        except ApiTimeoutError as exception:
            ansible_module.fail_json(
                msg=f"Timed out querying {self.display_name}: {exception}"
            )
        except ApiError as exception:
            ansible_module.fail_json(
                msg=(
                    f"Metadata service returned HTTP {exception.status} "
                    f"while querying {self.display_name}."
                )
            )
        except HTTPError as exception:
            ansible_module.fail_json(
                msg=(
                    f"Failed to query {self.display_name} from the Linode "
                    f"Metadata service: {exception}"
                )
            )
        except (TypeError, ValueError, UnicodeError, BadGzipFile):
            ansible_module.fail_json(
                msg=f"Failed to parse {self.display_name} response."
            )
        else:
            ansible_module.exit_json(**result)
