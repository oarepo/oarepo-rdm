# SPDX-FileCopyrightText: 2026 CESNET z.s.p.o
# SPDX-License-Identifier: MIT

"""DataCite rights serialization with titles missing in the default locale or empty."""

from __future__ import annotations

from datacite import schema43
from lxml import etree

from oarepo_rdm.resources.records.datacite import DataCite43Schema


def test_rights_fallback_to_other_language(app, monkeypatch):
    monkeypatch.setitem(app.config, "BABEL_DEFAULT_LOCALE", "cs")
    obj = {"metadata": {"rights": [{"title": {"en": "Custom"}}, {"title": {"cs": "Vlastní"}}]}}

    with app.test_request_context():
        rights = DataCite43Schema().get_rights(obj)

    assert rights == [{"rights": "Custom"}, {"rights": "Vlastní"}]
    # used to raise TypeError: bad argument type: NoneType(None)
    xml = etree.tostring(schema43.rights(None, rights), encoding="unicode")
    assert ">Custom</rights>" in xml
    assert ">Vlastní</rights>" in xml


def test_rights_empty_title(app, monkeypatch):
    """Empty titles (e.g. from OAI-PMH harvest) must not crash the serializer."""
    monkeypatch.setitem(app.config, "BABEL_DEFAULT_LOCALE", "cs")
    obj = {
        "metadata": {
            "rights": [
                {"title": {"en": "Custom"}},
                {"title": {}},
                {"link": "https://example.org/license"},
            ]
        }
    }

    with app.test_request_context():
        rights = DataCite43Schema().get_rights(obj)

    assert rights == [{"rights": "Custom"}, {}, {"rightsUri": "https://example.org/license"}]
    xml = etree.tostring(schema43.rights(None, rights), encoding="unicode")
    assert ">Custom</rights>" in xml
    assert 'rightsURI="https://example.org/license"' in xml
