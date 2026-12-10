"""Regression tests for independently stored intake uploads."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace

import pytest

from app.services.document import document_service
from app.services.document.document_service import DocumentService


@pytest.fixture
def service(monkeypatch, tmp_path):
    settings = SimpleNamespace(
        intake_upload_dir=str(tmp_path),
        intake_max_file_size_mb=1,
        intake_max_page_count=100,
    )
    monkeypatch.setattr(document_service, "get_settings", lambda: settings)
    return DocumentService()


@pytest.mark.asyncio
@pytest.mark.parametrize("concurrent", [False, True], ids=["sequential", "concurrent"])
async def test_same_named_uploads_keep_their_bytes(service, monkeypatch, tmp_path, concurrent):
    payloads = (b"first document", b"second document")
    write_barrier = Barrier(2, timeout=5) if concurrent else None

    async def save(payload):
        return await service.save_upload(payload, "intake.pdf", "application/pdf", "test-org", 42)

    with ThreadPoolExecutor(max_workers=2) as pool:

        async def run_in_executor(_executor, function, *args):
            def write():
                if write_barrier is not None:
                    write_barrier.wait()
                return function(*args)

            # A timer wakes the sandboxed event loop to collect the real write result.
            future = pool.submit(write)
            while not future.done():
                await asyncio.sleep(0.001)
            return future.result()

        monkeypatch.setattr(asyncio.get_running_loop(), "run_in_executor", run_in_executor)
        if concurrent:
            first, second = await asyncio.gather(*(save(payload) for payload in payloads))
        else:
            first, second = [await save(payload) for payload in payloads]

    assert first != second
    assert first.parent == second.parent == tmp_path / "test-org" / "42"
    assert first.read_bytes() == payloads[0]
    assert second.read_bytes() == payloads[1]


@pytest.mark.asyncio
async def test_oversized_upload_is_rejected_before_writing(service, tmp_path):
    payload = b"x" * (1024 * 1024 + 1)

    with pytest.raises(ValueError, match="exceeds maximum 1 MB"):
        await service.save_upload(payload, "intake.pdf", "application/pdf", "test-org", 42)

    assert list(tmp_path.iterdir()) == []
