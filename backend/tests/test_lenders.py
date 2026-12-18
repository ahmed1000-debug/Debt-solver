"""Validate the lender reference data and both authenticated REST routes."""
from datetime import date
from urllib.parse import urlparse

from app.modules.lenders.schemas import Lender
from app.modules.lenders.service import get_lender, list_lenders


def test_lender_dataset():
    lenders = list_lenders()
    assert len(lenders) >= 8
    assert len({lender.id for lender in lenders}) == len(lenders)
    for lender in lenders:
        assert isinstance(lender, Lender)
        assert lender.type in {"bnpl", "card", "loan", "store"}
        assert urlparse(lender.source_url).scheme == "https"
        assert urlparse(lender.source_url).netloc
        assert lender.last_checked <= date.today()
        assert get_lender(lender.id) == lender
        if lender.markup_range is not None:
            assert len(lender.markup_range) == 2
            assert 0 <= lender.markup_range[0] <= lender.markup_range[1]
    assert get_lender("does-not-exist") is None


def test_lender_endpoints(client, auth_header):
    response = client.get("/lenders", headers=auth_header)
    assert response.status_code == 200 and len(response.json()) >= 8
    result = client.get("/lenders/valu", headers=auth_header)
    assert result.status_code == 200 and result.json()["id"] == "valu"
    missing = client.get("/lenders/missing", headers=auth_header)
    assert missing.status_code == 404
    assert missing.json() == {"error": {"code": "not_found", "message": "Lender not found"}}
    assert client.get("/lenders").status_code == 401
    assert client.get("/lenders/valu").status_code == 401
