"""Read text out of pictures (photos, scanned pages) with the vision model."""
import base64

from app.modules.advisor.llm import LLMClient, TextDelta

_ASK = (
    "Transcribe all the text and numbers visible in this image exactly as written, in the "
    "original language. Keep tables as rows with ' | ' between cells. If there is no text, "
    "describe what the image shows in one sentence. Output only the transcription."
)


class ImageReader:
    def __init__(self, llm: LLMClient):
        self._llm = llm

    def read(self, image: bytes, mime: str) -> str:
        url = f"data:{mime};base64,{base64.b64encode(image).decode()}"
        messages = [{"role": "user", "content": [
            {"type": "text", "text": _ASK},
            {"type": "image_url", "image_url": {"url": url}},
        ]}]
        return "".join(e.text for e in self._llm.stream(messages, None) if isinstance(e, TextDelta)).strip()
