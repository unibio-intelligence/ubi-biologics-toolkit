from __future__ import annotations

import asyncio
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import httpx
import pytest

from ubi_biologics_client import AuthenticatedClient  # noqa: E402
from ubi_biologics_workflows import (  # noqa: E402
    ApprovalRequiredError,
    AsyncScientificRunsClient,
    PublicationError,
    ScientificRunsClient,
    WorkflowCancelledError,
    WorkflowTimeoutError,
)
from ubi_biologics_workflows.scientific_runs import ScientificRunError  # noqa: E402


def _envelope(data):
    return {"data": data, "meta": {"request_id": "req_test", "trace_id": "trace_test"}}


def _job(state: str = "succeeded", publication_state: str = "published"):
    return {
        "id": "job_1",
        "run_id": "run_1",
        "destination_project_id": "project_1",
        "state": state,
        "resource_class": "cpu-small",
        "attempt_count": 1,
        "max_attempts": 3,
        "cancellation_requested": False,
        "publication_state": publication_state,
        "staged_outputs": [],
        "pricing": {"credit_cost": 2, "pricing_note": "fixed"},
        "created_at": "2026-08-19T00:00:00Z",
        "updated_at": "2026-08-19T00:00:01Z",
        "completed_at": "2026-08-19T00:00:01Z",
    }


def _preview(approval_required: bool = False):
    return {
        "preview_digest": "preview_digest_1",
        "preview_receipt": "signed-preview-receipt",
        "approval_required": approval_required,
        "pricing": {"credit_cost": 2, "pricing_note": "fixed"},
    }


def _submission():
    return {"jobs": [_job("queued", "pending")], "run": {"id": "run_1"}}


def _artifact():
    return {"id": "artifact_1", "name": "result.json", "media_type": "application/json"}


def test_sync_workflow_reuses_project_and_submission_key_then_downloads_artifact():
    calls: list[tuple[str, str]] = []
    submit_keys: list[str] = []
    submit_count = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal submit_count
        calls.append((request.method, request.url.path))
        if request.url.path == "/api/v1/projects/default":
            return httpx.Response(200, json=_envelope({"id": "project_1"}))
        if request.url.path == "/api/v1/runs/preview":
            assert json.loads(request.content)["destination_project_id"] == "project_1"
            return httpx.Response(200, json=_envelope(_preview()))
        if request.url.path == "/api/v1/runs" and request.method == "POST":
            submit_count += 1
            submit_keys.append(request.headers["Idempotency-Key"])
            assert (
                json.loads(request.content)["preview_receipt"]
                == "signed-preview-receipt"
            )
            if submit_count == 1:
                return httpx.Response(
                    503,
                    json={
                        "error": {
                            "code": "CAPACITY_UNAVAILABLE",
                            "message": "retry",
                            "retryable": True,
                        }
                    },
                )
            return httpx.Response(202, json=_envelope(_submission()))
        if request.url.path.endswith("/events/stream"):
            event = {
                "id": "event_1",
                "job_id": "job_1",
                "sequence": 1,
                "event_type": "job.started",
                "data": {},
                "created_at": "2026-08-19T00:00:00Z",
            }
            return httpx.Response(
                200,
                text=f"id: 1\nevent: job.started\ndata: {json.dumps(event)}\n\n",
                headers={"content-type": "text/event-stream"},
            )
        if request.url.path == "/api/v1/jobs/job_1":
            return httpx.Response(200, json=_envelope(_job()))
        if request.url.path == "/api/v1/jobs/job_1/detail":
            return httpx.Response(200, json=_envelope({"artifacts": [_artifact()]}))
        if request.url.path == "/api/v1/artifacts/artifact_1/content":
            return httpx.Response(200, content=b'{"ok":true}')
        raise AssertionError(f"Unexpected request: {request.method} {request.url}")

    raw_client = httpx.Client(
        base_url="https://biologics.unibiointelligence.com",
        transport=httpx.MockTransport(handler),
    )
    generated = AuthenticatedClient(
        base_url="https://biologics.unibiointelligence.com", token="token"
    ).set_httpx_client(raw_client)
    events = []
    state_changes = []
    submitted_at: list[int] = []
    workflow = ScientificRunsClient(generated, sleep=lambda _seconds: None)

    result = workflow.run(
        {"capability_id": "abnumber.annotate"},
        idempotency_key="stable-key",
        on_submitted=lambda _submission: submitted_at.append(len(calls)),
        on_event=events.append,
        on_state_change=state_changes.append,
        download_artifacts=True,
    )

    assert submit_keys == ["stable-key", "stable-key"]
    assert submitted_at[0] < next(
        index
        for index, call in enumerate(calls, start=1)
        if call[1] == "/api/v1/jobs/job_1"
    )
    assert Counter(path for _, path in calls)["/api/v1/projects/default"] == 1
    assert events[0]["sequence"] == 1
    assert [job["state"] for job in state_changes] == ["succeeded"]
    assert result.jobs[0]["state"] == "succeeded"
    assert result.artifacts[0]["id"] == "artifact_1"
    assert result.artifact_contents["artifact_1"] == b'{"ok":true}'


def test_sync_cancel_uses_explicit_governed_endpoint_and_stable_key():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/jobs/job_1/cancel"
        assert request.headers["Idempotency-Key"] == "cancel-key"
        assert json.loads(request.content) == {"reason": "user request"}
        return httpx.Response(200, json=_envelope(_job("cancel_requested", "pending")))

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    generated.set_httpx_client(
        httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        )
    )

    cancelled = ScientificRunsClient(generated).cancel(
        "job_1", reason="user request", idempotency_key="cancel-key"
    )

    assert cancelled["state"] == "cancel_requested"


def test_sync_exact_artifact_download_enforces_ceiling_size_and_checksum():
    content = b'{"ok":true}'

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/artifacts/artifact_1/content"
        return httpx.Response(
            200,
            headers={"content-length": str(len(content))},
            content=content,
        )

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    generated.set_httpx_client(
        httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        )
    )
    workflow = ScientificRunsClient(generated)
    artifact = {
        "id": "artifact_1",
        "size_bytes": len(content),
        "checksum_hex": hashlib.sha256(content).hexdigest(),
    }

    assert workflow.download_artifact_exact(artifact, max_bytes=1024) == content
    with pytest.raises(PublicationError) as too_large:
        workflow.download_artifact_exact(artifact, max_bytes=4)
    assert too_large.value.code == "ARTIFACT_TOO_LARGE"

    corrupt_metadata = {**artifact, "checksum_hex": "0" * 64}
    with pytest.raises(PublicationError) as corrupt:
        workflow.download_artifact_exact(corrupt_metadata, max_bytes=1024)
    assert corrupt.value.code == "ARTIFACT_INTEGRITY_MISMATCH"


def test_sync_workflow_falls_back_to_polling_and_detects_publication_failure():
    states = iter([_job("running", "pending"), _job("succeeded", "failed")])
    sleeps: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/events/stream"):
            return httpx.Response(200, json={"not": "sse"})
        if request.url.path == "/api/v1/jobs/job_1":
            return httpx.Response(
                200, json=_envelope(next(states)), headers={"Retry-After": "3"}
            )
        raise AssertionError(str(request.url))

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    generated.set_httpx_client(
        httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        )
    )
    workflow = ScientificRunsClient(generated, sleep=sleeps.append)

    with pytest.raises(PublicationError) as caught:
        workflow.wait_for_job("job_1", max_poll_interval=2)
    assert caught.value.code == "JOB_PUBLICATION_INCOMPLETE"
    assert sleeps == [3]


@pytest.mark.parametrize("read_timeout", [0.1, 5.0], ids=["configured", "wait-budget"])
def test_sync_status_read_uses_remaining_wait_budget(read_timeout):
    now = 0.0

    def handler(request):
        nonlocal now
        assert request.url.path == "/api/v1/jobs/job_1"
        limits = request.extensions["timeout"]
        assert limits == {
            "connect": 0.05,
            "read": min(read_timeout, 0.2),
            "write": 0.2,
            "pool": 0.2,
        }
        now += limits["read"]
        raise httpx.ReadTimeout("Waiting for Job status headers", request=request)

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    with httpx.Client(
        base_url="https://example.test",
        timeout=httpx.Timeout(read_timeout, connect=0.05, write=None, pool=5.0),
        transport=httpx.MockTransport(handler),
    ) as client:
        generated.set_httpx_client(client)
        workflow = ScientificRunsClient(generated, clock=lambda: now)
        expected = httpx.ReadTimeout if read_timeout < 0.2 else WorkflowTimeoutError
        with pytest.raises(expected) as caught:
            workflow.wait_for_job("job_1", timeout=0.2, use_sse=False)

    if isinstance(caught.value, WorkflowTimeoutError):
        assert caught.value.code == "LOCAL_WAIT_TIMEOUT"


@pytest.mark.parametrize("local_cancel", [False, True], ids=["deadline", "cancel"])
def test_sync_status_stream_stops_between_body_chunks(local_cancel):
    now = 0.0
    closed = False

    class StatusBody(httpx.SyncByteStream):
        def __iter__(self):
            nonlocal now
            yield b'{"data":'
            now = 0.25
            yield b'{"state":"running"}'
            pytest.fail("Read another chunk after the local wait ended")

        def close(self):
            nonlocal closed
            closed = True

    def handler(request):
        assert request.url.path == "/api/v1/jobs/job_1"
        return httpx.Response(200, stream=StatusBody())

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    with httpx.Client(
        base_url="https://example.test", transport=httpx.MockTransport(handler)
    ) as client:
        generated.set_httpx_client(client)
        workflow = ScientificRunsClient(generated, clock=lambda: now)
        expected = WorkflowCancelledError if local_cancel else WorkflowTimeoutError
        with pytest.raises(expected):
            workflow.wait_for_job(
                "job_1",
                timeout=0.2,
                use_sse=False,
                cancelled=lambda: local_cancel and now > 0,
            )
    assert closed


def test_sync_status_poll_preserves_error_from_streamed_response():
    def handler(request):
        assert request.url.path == "/api/v1/jobs/job_1"
        return httpx.Response(
            503, stream=httpx.ByteStream(b'{"error":{"code":"STATUS_UNAVAILABLE"}}')
        )

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    with httpx.Client(
        base_url="https://example.test", transport=httpx.MockTransport(handler)
    ) as client:
        generated.set_httpx_client(client)
        with pytest.raises(ScientificRunError) as caught:
            ScientificRunsClient(generated).wait_for_job("job_1", use_sse=False)
    assert caught.value.code == "STATUS_UNAVAILABLE"
    assert caught.value.status_code == 503
    assert caught.value.retryable


@pytest.mark.parametrize("async_client", [False, True], ids=["sync", "async"])
@pytest.mark.parametrize("stop", ["completion", "cancelled", "timeout"])
@pytest.mark.parametrize("random_value", [0.5, 0.95], ids=["mid-jitter", "high-jitter"])
def test_long_job_polling_grows_only_to_the_cap(async_client, stop, random_value):
    polls = 0
    elapsed = 0.0
    delays = []

    def handler(request):
        nonlocal polls
        assert (request.method, request.url.path) == ("GET", "/api/v1/jobs/job_1")
        polls += 1
        state = "succeeded" if stop == "completion" and polls >= 1101 else "running"
        return httpx.Response(200, json=_envelope(_job(state)))

    def advance(seconds):
        nonlocal elapsed
        delays.append(seconds)
        elapsed += seconds

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    options = {
        "clock": lambda: elapsed,
        "random": lambda: random_value,
    }
    wait_options = {
        "timeout": 2150 if stop == "timeout" else 2500,
        "use_sse": False,
        "initial_poll_interval": 0.5,
        "max_poll_interval": 2.0,
        "cancelled": lambda: stop == "cancelled" and polls >= 1101,
    }

    async def wait_async():
        async def sleep(seconds):
            advance(seconds)

        async with httpx.AsyncClient(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        ) as transport:
            generated.set_async_httpx_client(transport)
            return await AsyncScientificRunsClient(
                generated,
                sleep=sleep,
                **options,
            ).wait_for_job("job_1", **wait_options)

    def wait():
        if async_client:
            return asyncio.run(wait_async())
        with httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        ) as transport:
            generated.set_httpx_client(transport)
            return ScientificRunsClient(
                generated,
                sleep=advance,
                **options,
            ).wait_for_job("job_1", **wait_options)

    if stop == "cancelled":
        with pytest.raises(WorkflowCancelledError):
            wait()
    elif stop == "timeout":
        with pytest.raises(WorkflowTimeoutError):
            wait()
    else:
        assert wait()["state"] == "succeeded"
    assert polls > 1025
    expected = (
        [0.5, 1.0, 1.75, 1.75] if random_value == 0.5 else [0.6125, 1.225, 1.975, 1.975]
    )
    assert delays[:4] == pytest.approx(expected)
    assert max(delays) == pytest.approx(expected[-1])
    assert max(delays) <= 2.0


def test_sync_workflow_reads_retryable_stream_error_before_polling_fallback():
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.path.endswith("/events/stream"):
            return httpx.Response(
                503,
                json={
                    "error": {
                        "code": "CAPACITY_UNAVAILABLE",
                        "message": "stream temporarily unavailable",
                        "retryable": True,
                    }
                },
            )
        if request.url.path == "/api/v1/jobs/job_1":
            return httpx.Response(200, json=_envelope(_job()))
        raise AssertionError(str(request.url))

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    generated.set_httpx_client(
        httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        )
    )

    job = ScientificRunsClient(generated).wait_for_job("job_1")

    assert job["state"] == "succeeded"
    assert calls == [
        "/api/v1/jobs/job_1/events/stream",
        "/api/v1/jobs/job_1",
    ]


@pytest.mark.parametrize("async_client", [False, True], ids=["sync", "async"])
@pytest.mark.parametrize("mode", ["reconnect", "cancelled", "oversized"])
def test_progress_is_delivered_before_close_and_resumes_without_replay(
    async_client, mode
):
    seen = []
    closed = []
    cursors = []
    polls = 0

    class Stream(httpx.SyncByteStream, httpx.AsyncByteStream):
        def __init__(self, number):
            self.number = number

        def __iter__(self):
            if mode == "oversized":
                yield b"data: " + b"x" * (1024 * 1024)
                raise AssertionError("The SDK should have closed an oversized frame")
            if self.number == 1:
                yield b'id: 1\r\ndata: {"seq'
                yield b'uence":1}\r\n\r'
                yield b'\ndata: {"sequence":'
                assert seen == [1], "The event must arrive before the next chunk"
                if mode == "cancelled":
                    raise AssertionError(
                        "The local waiter already requested cancellation"
                    )
                yield b"2}\n\n"
                assert seen == [1, 2], "The stream is still open"
                raise httpx.ReadError("synthetic disconnect")
            yield b'data: {"sequence":2}\n\ndata: {"sequence":3}\n\n'

        async def __aiter__(self):
            for chunk in self:
                yield chunk

        def close(self):
            closed.append(self.number)

        async def aclose(self):
            self.close()

    def handler(request):
        nonlocal polls
        if request.url.path == "/api/v1/jobs/job_1/events/stream":
            cursors.append(int(request.url.params["after_sequence"]))
            return httpx.Response(
                200,
                headers={"content-type": "text/event-stream"},
                stream=Stream(len(cursors)),
            )
        assert (request.method, request.url.path) == ("GET", "/api/v1/jobs/job_1")
        polls += 1
        state = "running" if mode == "reconnect" and polls == 1 else "succeeded"
        return httpx.Response(200, json=_envelope(_job(state)))

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    options = {
        "on_event": lambda event: seen.append(event["sequence"]),
        "cancelled": lambda: mode == "cancelled" and bool(seen),
    }

    async def async_wait():
        async def sleep(_seconds):
            pass

        async with httpx.AsyncClient(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        ) as transport:
            generated.set_async_httpx_client(transport)
            return await AsyncScientificRunsClient(generated, sleep=sleep).wait_for_job(
                "job_1",
                **options,
            )

    def wait():
        if async_client:
            return asyncio.run(async_wait())
        with httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        ) as transport:
            generated.set_httpx_client(transport)
            return ScientificRunsClient(
                generated, sleep=lambda _seconds: None
            ).wait_for_job(
                "job_1",
                **options,
            )

    if mode == "cancelled":
        with pytest.raises(WorkflowCancelledError):
            wait()
        assert (cursors, seen, closed, polls) == ([0], [1], [1], 0)
    else:
        assert wait()["state"] == "succeeded"
        if mode == "reconnect":
            assert (cursors, seen, closed, polls) == ([0, 2], [1, 2, 3], [1, 2], 2)
        else:
            assert (cursors, seen, closed, polls) == ([0], [], [1], 1)


@pytest.mark.parametrize("async_client", [False, True], ids=["sync", "async"])
@pytest.mark.parametrize("local_cancel", [False, True], ids=["deadline", "cancel"])
def test_heartbeat_only_stream_checks_local_wait_limits(async_client, local_cancel):
    now = 0.0
    closed = False

    class Stream(httpx.SyncByteStream, httpx.AsyncByteStream):
        def __iter__(self):
            nonlocal now
            now = 0.2
            yield b": waiting for events\n\n"
            raise AssertionError("The waiter continued reading after it should stop")

        async def __aiter__(self):
            for chunk in self:
                yield chunk

        def close(self):
            nonlocal closed
            closed = True

        async def aclose(self):
            self.close()

    def handler(request):
        assert request.url.path == "/api/v1/jobs/job_1/events/stream"
        if not async_client:
            assert request.extensions["timeout"]["read"] == 0.15
            assert request.extensions["timeout"]["connect"] == 0.1
        return httpx.Response(
            200, headers={"content-type": "text/event-stream"}, stream=Stream()
        )

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    transport = httpx.MockTransport(handler)
    options = {"timeout": 0.15, "cancelled": lambda: local_cancel and now > 0}

    async def wait_async():
        async with httpx.AsyncClient(
            base_url="https://example.test", transport=transport
        ) as client:
            generated.set_async_httpx_client(client)
            await AsyncScientificRunsClient(generated, clock=lambda: now).wait_for_job(
                "job_1", **options
            )

    error = WorkflowCancelledError if local_cancel else WorkflowTimeoutError
    with pytest.raises(error):
        if async_client:
            asyncio.run(wait_async())
        else:
            with httpx.Client(
                base_url="https://example.test",
                transport=transport,
                timeout=httpx.Timeout(5, connect=0.1),
            ) as client:
                generated.set_httpx_client(client)
                ScientificRunsClient(generated, clock=lambda: now).wait_for_job(
                    "job_1", **options
                )
    assert closed


def test_sync_workflow_stops_before_submission_when_platform_approval_is_required():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/runs/preview":
            return httpx.Response(200, json=_envelope(_preview(True)))
        raise AssertionError("Approval-required workflow must not submit directly")

    generated = AuthenticatedClient(base_url="https://example.test", token="token")
    generated.set_httpx_client(
        httpx.Client(
            base_url="https://example.test", transport=httpx.MockTransport(handler)
        )
    )
    workflow = ScientificRunsClient(generated)

    with pytest.raises(ApprovalRequiredError):
        workflow.run(
            {"capability_id": "external.write", "destination_project_id": "project_1"}
        )


def test_async_workflow_supports_resume_and_artifact_download():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/events/stream"):
            return httpx.Response(
                200,
                text=": no new events\n\n",
                headers={"content-type": "text/event-stream"},
            )
        if request.url.path == "/api/v1/jobs/job_1":
            return httpx.Response(200, json=_envelope(_job()))
        if request.url.path == "/api/v1/jobs/job_1/detail":
            return httpx.Response(200, json=_envelope({"artifacts": [_artifact()]}))
        if request.url.path == "/api/v1/artifacts/artifact_1/content":
            return httpx.Response(200, content=b"artifact")
        raise AssertionError(str(request.url))

    async def exercise() -> None:
        generated = AuthenticatedClient(base_url="https://example.test", token="token")
        generated.set_async_httpx_client(
            httpx.AsyncClient(
                base_url="https://example.test", transport=httpx.MockTransport(handler)
            )
        )
        workflow = AsyncScientificRunsClient(generated)

        result = await workflow.resume("job_1", download_artifacts=True)

        assert result.jobs[0]["state"] == "succeeded"
        assert result.artifact_contents == {"artifact_1": b"artifact"}
        exact = await workflow.download_artifact_exact(
            {
                "id": "artifact_1",
                "size_bytes": len(b"artifact"),
                "checksum_hex": hashlib.sha256(b"artifact").hexdigest(),
            },
            max_bytes=1024,
        )
        assert exact == b"artifact"
        await generated.get_async_httpx_client().aclose()

    asyncio.run(exercise())


def test_async_workflow_reads_retryable_stream_error_before_polling_fallback():
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.path.endswith("/events/stream"):
            return httpx.Response(
                503,
                json={
                    "error": {
                        "code": "CAPACITY_UNAVAILABLE",
                        "message": "stream temporarily unavailable",
                        "retryable": True,
                    }
                },
            )
        if request.url.path == "/api/v1/jobs/job_1":
            return httpx.Response(200, json=_envelope(_job()))
        raise AssertionError(str(request.url))

    async def exercise() -> None:
        generated = AuthenticatedClient(base_url="https://example.test", token="token")
        generated.set_async_httpx_client(
            httpx.AsyncClient(
                base_url="https://example.test", transport=httpx.MockTransport(handler)
            )
        )
        workflow = AsyncScientificRunsClient(generated)

        job = await workflow.wait_for_job("job_1")

        assert job["state"] == "succeeded"
        await generated.get_async_httpx_client().aclose()

    asyncio.run(exercise())
    assert calls == [
        "/api/v1/jobs/job_1/events/stream",
        "/api/v1/jobs/job_1",
    ]
