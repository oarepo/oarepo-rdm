# SPDX-FileCopyrightText: 2026 CESNET z.s.p.o
# SPDX-License-Identifier: MIT

"""DataCite serializers tolerating rights with an empty title."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from datacite import schema43
from flask_resources import BaseListSchema, JSONSerializer, MarshmallowSerializer
from flask_resources.serializers import SimpleSerializer
from invenio_rdm_records.contrib.journal.processors import JournalDataciteDumper
from invenio_rdm_records.resources.serializers.datacite.schema import (
    DataCite43Schema as RDMDataCite43Schema,
)

if TYPE_CHECKING:
    from collections.abc import Mapping


class DataCite43Schema(RDMDataCite43Schema):
    """DataCite 4.3 schema tolerating rights with an empty title.

    Upstream falls back to any title language, but crashes (``IndexError``) when the
    title is empty, which happens e.g. with records harvested via OAI-PMH.
    """

    def get_rights(self, obj: Mapping[str, Any]) -> list[Mapping[str, Any]] | None:
        """Get rights, omitting the rights text where the title is empty."""
        rights = obj.get("metadata", {}).get("rights") or []
        if all(right.get("title") for right in rights):
            return super().get_rights(obj)

        # placeholder title, so that upstream still emits rightsIdentifier/rightsUri
        patched_rights = [right if right.get("title") else {**right, "title": {"en": ""}} for right in rights]
        result = super().get_rights({**obj, "metadata": {**obj["metadata"], "rights": patched_rights}})
        if not result:  # None or marshmallow.missing
            return result
        return [
            {k: v for k, v in entry.items() if not (k == "rights" and v == "")}
            for entry in cast("list[dict[str, Any]]", result)
        ]


class DataCite43JSONSerializer(MarshmallowSerializer):
    """DataCite 4.3 JSON serializer using the patched schema."""

    def __init__(self, is_parent: bool = False, **options: Any) -> None:
        """Construct the serializer."""
        super().__init__(
            format_serializer_cls=JSONSerializer,
            object_schema_cls=DataCite43Schema,
            list_schema_cls=BaseListSchema,
            schema_kwargs={"dumpers": [JournalDataciteDumper()], "is_parent": is_parent},
            **options,
        )


class DataCite43XMLSerializer(MarshmallowSerializer):
    """DataCite 4.3 XML serializer using the patched schema."""

    def __init__(self, **options: Any) -> None:
        """Construct the serializer."""
        super().__init__(
            format_serializer_cls=SimpleSerializer,
            object_schema_cls=DataCite43Schema,
            list_schema_cls=BaseListSchema,
            schema_kwargs={"dumpers": [JournalDataciteDumper()]},
            encoder=options.get("encoder", schema43.tostring),
        )
