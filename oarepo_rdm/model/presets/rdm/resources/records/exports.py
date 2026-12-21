# SPDX-FileCopyrightText: 2025 CESNET z.s.p.o
# SPDX-License-Identifier: MIT

"""Preset for adding default exports to RDM-complete models."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, override

from invenio_i18n import lazy_gettext as _
from invenio_rdm_records.resources.config import csl_url_args_retriever
from invenio_rdm_records.resources.serializers import (
    BibtexSerializer,
    CSLJSONSerializer,
    CSVRecordSerializer,
    DataPackageSerializer,
    DCATSerializer,
    DublinCoreXMLSerializer,
    GeoJSONSerializer,
    MARCXMLSerializer,
    SchemaorgJSONLDSerializer,
    StringCitationSerializer,
)
from oarepo_model.customizations import AddMetadataExport, Customization
from oarepo_model.presets import Preset

from oarepo_rdm.resources.records.datacite import DataCite43JSONSerializer, DataCite43XMLSerializer

if TYPE_CHECKING:
    from collections.abc import Generator

    from oarepo_model.builder import InvenioModelBuilder
    from oarepo_model.model import InvenioModel


class RDMCompleteExportsPreset(Preset):
    """Preset for exporting RDM-complete models."""

    modifies = ("exports",)

    @override
    def apply(
        self,
        builder: InvenioModelBuilder,
        model: InvenioModel,
        dependencies: dict[str, Any],
    ) -> Generator[Customization]:
        # Explicit extensions: the mimetype guess depends on the host's mime tables and maps +xml to .xsl
        yield AddMetadataExport(
            code="json-ld",
            name=_("JSON-LD (schema.org)"),
            mimetype="application/ld+json",
            extension=".jsonld",
            serializer=SchemaorgJSONLDSerializer(),
        )
        yield AddMetadataExport(
            code="csv-full",
            name=_("CSV (full)"),
            mimetype="text/vnd.inveniordm.v1.full+csv",
            serializer=CSVRecordSerializer(),
        )
        yield AddMetadataExport(
            code="csv-simple",
            name=_("CSV (simple)"),
            mimetype="text/vnd.inveniordm.v1.simple+csv",
            serializer=CSVRecordSerializer(
                csv_included_fields=[
                    "id",
                    "created",
                    "pids.doi.identifier",
                    "metadata.title",
                    "metadata.description",
                    "metadata.resource_type.title.en",
                    "metadata.publication_date",
                    "metadata.creators.person_or_org.type",
                    "metadata.creators.person_or_org.name",
                    "metadata.rights.id",
                ],
                collapse_lists=True,
            ),
        )
        yield AddMetadataExport(
            code="marcxml",
            name=_("MARCXML"),
            mimetype="application/marcxml+xml",
            extension=".xml",
            serializer=MARCXMLSerializer(),
            oai_metadata_prefix="marcxml",
            oai_schema="https://www.loc.gov/standards/marcxml/schema/MARC21slim.xsd",
            oai_namespace="https://www.loc.gov/standards/marcxml/",
        )
        yield AddMetadataExport(
            code="csl",
            name=_("CSL JSON"),
            mimetype="application/vnd.citationstyles.csl+json",
            serializer=CSLJSONSerializer(),
        )
        yield AddMetadataExport(
            code="geojson",
            name=_("GeoJSON"),
            mimetype="application/vnd.geo+json",
            serializer=GeoJSONSerializer(),
        )
        yield AddMetadataExport(
            code="datacite-xml",
            name=_("DataCite XML"),
            mimetype="application/vnd.datacite.datacite+xml",
            extension=".xml",
            serializer=DataCite43XMLSerializer(),
            oai_metadata_prefix="datacite",
            oai_schema="http://schema.datacite.org/meta/kernel-4.5/metadata.xsd",
            oai_namespace="http://datacite.org/schema/kernel-4",
        )
        yield AddMetadataExport(
            code="datacite-json",
            name=_("DataCite JSON"),
            mimetype="application/vnd.datacite.datacite+json",
            serializer=DataCite43JSONSerializer(),
        )
        yield AddMetadataExport(
            code="datapackage",
            name=_("Data Package"),
            mimetype="application/vnd.datapackage.ld+json",
            serializer=DataPackageSerializer(),
        )
        yield AddMetadataExport(
            code="dublincore",
            name=_("Dublin Core XML"),
            mimetype="application/x-dc+xml",
            extension=".xml",
            serializer=DublinCoreXMLSerializer(),
            oai_metadata_prefix="oai_dc",
            oai_schema="http://www.openarchives.org/OAI/2.0/oai_dc.xsd",
            oai_namespace="http://www.openarchives.org/OAI/2.0/oai_dc/",
        )
        yield AddMetadataExport(
            code="bibtex",
            name=_("BibTeX"),
            mimetype="application/x-bibtex",
            extension=".bib",
            serializer=BibtexSerializer(),
        )
        yield AddMetadataExport(
            code="dcat-ap",
            name=_("DCAT XML"),
            mimetype="application/dcat+xml",
            extension=".xml",
            serializer=DCATSerializer(),
        )
        # formatted citation string used by the record landing page's citation box
        yield AddMetadataExport(
            code="bibliography",
            name=_("Bibliography"),
            mimetype="text/x-bibliography",
            extension=".txt",
            serializer=StringCitationSerializer(url_args_retriever=csl_url_args_retriever),
            display=False,
        )
