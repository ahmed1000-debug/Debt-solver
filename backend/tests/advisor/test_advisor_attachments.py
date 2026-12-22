"""Uploading files for the advisor: reading each type, limits, privacy and use in a chat."""
import io

import pymupdf
import pytest
from docx import Document
from openpyxl import Workbook
from PIL import Image

from advisor_helpers import answer_text, parse_sse, register, seed_user
from app.modules.advisor.llm.fake import say


@pytest.fixture()
def user(client):
    return seed_user(client)


def upload(client, headers, name, data, content_type="application/octet-stream"):
    return client.post("/advisor/attachments", headers=headers,
                       files={"file": (name, data, content_type)})


def make_pdf(text: str | None) -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_text((72, 72), text)
    else:  # a "scan": the page holds only a picture
        picture = io.BytesIO()
        Image.new("RGB", (200, 100), "white").save(picture, format="PNG")
        page.insert_image(pymupdf.Rect(50, 50, 250, 150), stream=picture.getvalue())
    return document.tobytes()


def make_docx() -> bytes:
    document = Document()
    document.add_paragraph("Loan contract: monthly installment 1250 EGP")
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


def make_xlsx() -> bytes:
    book = Workbook()
    book.active.append(["Debt", "Balance"])
    book.active.append(["Phone", 8000])
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def make_image() -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (64, 64), "white").save(out, format="PNG")
    return out.getvalue()


def test_text_files_are_read_without_the_model(client, user, use_llm):
    _, headers, _ = user
    llm = use_llm([])
    cases = [("a.pdf", make_pdf("Installment 900 EGP due monthly for a long time. " * 3), "pdf", "900 EGP"),
             ("b.docx", make_docx(), "word", "1250 EGP"),
             ("c.xlsx", make_xlsx(), "excel", "Phone | 8000"),
             ("d.txt", b"hello 77", "text", "hello 77")]
    for name, data, kind, expected in cases:
        response = upload(client, headers, name, data)
        assert response.status_code == 201, response.text
        assert response.json()["kind"] == kind and response.json()["filename"] == name
    assert llm.requests == []  # none of these needed the vision model


def test_photos_and_scanned_pdfs_are_transcribed_by_the_model(client, user, use_llm):
    _, headers, _ = user
    llm = use_llm([say("Receipt total 450 EGP"), say("Scanned statement balance 3100")])
    assert upload(client, headers, "r.png", make_image()).json()["kind"] == "image"
    assert upload(client, headers, "s.pdf", make_pdf(None)).json()["kind"] == "pdf"
    sent = llm.requests[0]["messages"][0]["content"]
    assert sent[1]["type"] == "image_url" and sent[1]["image_url"]["url"].startswith("data:image/jpeg;base64,")


def test_bad_uploads_are_rejected_with_clear_errors(client, user, use_llm):
    _, headers, _ = user
    use_llm([])
    assert upload(client, headers, "x.exe", b"MZ").status_code == 415
    assert upload(client, headers, "x.pdf", b"not a pdf").status_code == 422
    assert upload(client, headers, "x.txt", b"   ").json()["error"]["code"] == "empty_file"
    assert upload(client, headers, "big.txt", b"a" * (10 * 1024 * 1024 + 1)).status_code == 413
    assert client.post("/advisor/attachments", files={"file": ("a.txt", b"x")}).status_code == 401


def test_the_advisor_reads_attached_files_and_may_quote_their_numbers(client, user, use_llm):
    _, headers, _ = user
    file_id = upload(client, headers, "contract.docx", make_docx()).json()["id"]
    llm = use_llm([say("Your contract says the installment is 1250 EGP.")])
    response = client.post("/advisor/chat", headers=headers,
                           json={"message": "read this", "attachment_ids": [file_id]})
    assert "1250 EGP" in answer_text(parse_sse(response.text))
    sent = llm.requests[0]["messages"][-1]["content"]
    assert '<attached_file name="contract.docx"' in sent and "1250 EGP" in sent

    conversation_id = parse_sse(response.text)[-1][1]["conversation_id"]
    stored = client.get(f"/advisor/conversations/{conversation_id}", headers=headers).json()
    assert stored[0]["attachments"] == [{"id": file_id, "filename": "contract.docx", "kind": "word"}]
    assert stored[0]["content"] == "read this"  # the file text is not stored in the message

    llm = use_llm([say("Still 1250."), say("Contract")])  # a follow-up still sees the file
    client.post("/advisor/chat", headers=headers,
                json={"message": "and now?", "conversation_id": conversation_id})
    assert "1250 EGP" in str([m["content"] for m in llm.requests[0]["messages"]])


def test_files_belong_to_one_user_and_one_message(client, user, use_llm):
    _, headers, _ = user
    file_id = upload(client, headers, "a.txt", b"secret 12").json()["id"]
    _, other = register(client, "thief@example.com")
    use_llm([say("Hi.")])
    assert client.post("/advisor/chat", headers=other,
                       json={"message": "hi", "attachment_ids": [file_id]}).status_code == 404
    assert client.delete(f"/advisor/attachments/{file_id}", headers=other).status_code == 404

    use_llm([say("Hi."), say("Title")])
    assert client.post("/advisor/chat", headers=headers,
                       json={"message": "hi", "attachment_ids": [file_id]}).status_code == 200
    use_llm([say("Hi.")])  # already sent once: it cannot be attached again or removed
    assert client.post("/advisor/chat", headers=headers,
                       json={"message": "again", "attachment_ids": [file_id]}).status_code == 404


def test_removing_an_upload_and_the_per_message_limit(client, user, use_llm):
    _, headers, _ = user
    ids = [upload(client, headers, f"{i}.txt", b"text 1").json()["id"] for i in range(6)]
    assert client.delete(f"/advisor/attachments/{ids[0]}", headers=headers).status_code == 204
    use_llm([say("Hi.")])
    assert client.post("/advisor/chat", headers=headers,
                       json={"message": "hi", "attachment_ids": [ids[1], ids[0]]}).status_code == 404
    use_llm([say("Hi.")])
    assert client.post("/advisor/chat", headers=headers,
                       json={"message": "hi", "attachment_ids": ids}).status_code == 422
