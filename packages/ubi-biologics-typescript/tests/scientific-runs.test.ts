import assert from 'node:assert/strict';
import test from 'node:test';

import {
	ExecutionError,
	PublicationError,
	ScientificRunsClient,
	type Job,
	type RunPreview,
	type RunSubmission
} from '../src/scientific-runs.js';

const envelope = <T>(data: T) => ({
	data,
	meta: { request_id: 'req_test', trace_id: 'trace_test' }
});

function job(state: Job['state'] = 'succeeded', publication_state = 'published'): Job {
	return {
		id: 'job_1',
		run_id: 'run_1',
		destination_project_id: 'project_1',
		state,
		resource_class: 'cpu-small',
		attempt_count: 1,
		max_attempts: 3,
		cancellation_requested: false,
		publication_state,
		staged_outputs: [],
		pricing: {
			credit_cost: 2,
			pricing_note: 'fixed',
			billing_unit: 'credits',
			pricing_model: 'ubi_fixed_operation_credits_v1'
		},
		created_at: '2026-08-19T00:00:00Z',
		updated_at: '2026-08-19T00:00:01Z'
	};
}

const preview: RunPreview = {
	approval_required: false,
	binding_digest: 'binding_1',
	capability_id: 'abnumber.annotate',
	capability_version: '1.0.0',
	estimates: {},
	expected_outputs: [],
	normalized_inputs: [],
	normalized_parameters: {},
	policy: {},
	preview_digest: 'preview_1',
	preview_receipt: 'signed-preview-receipt',
	pricing: {
		credit_cost: 2,
		pricing_note: 'fixed',
		billing_unit: 'credits',
		pricing_model: 'ubi_fixed_operation_credits_v1'
	},
	side_effect_class: 'reversible_write',
	valid: true,
	workbench_href: '/projects/project_1'
};

const submission: RunSubmission = {
	expected_outputs: [],
	jobs: [job('queued', 'pending')],
	pricing: {
		credit_cost: 2,
		pricing_note: 'fixed',
		billing_unit: 'credits',
		pricing_model: 'ubi_fixed_operation_credits_v1'
	},
	run: {
		id: 'run_1',
		binding_digest: 'binding_1',
		capability_id: 'abnumber.annotate',
		capability_version: '1.0.0',
		created_at: '2026-08-19T00:00:00Z',
		destination_project_id: 'project_1',
		initiating_principal_id: 'principal_1',
		mode: 'execute',
		output_manifest: [],
		parameters: {},
		side_effect_class: 'reversible_write',
		state: 'ready',
		updated_at: '2026-08-19T00:00:00Z'
	},
	status_href: '/api/v1/jobs/job_1',
	workbench_href: '/projects/project_1'
};

test('automatic workflow reuses one idempotency key and calls onSubmitted before waiting', async () => {
	const calls: string[] = [];
	const keys: string[] = [];
	let submissions = 0;
	const fetcher: typeof fetch = async (input, init) => {
		assert.equal(new Headers(init?.headers).get('X-Ubi-Client'), 'sdk');
		const url = new URL(String(input));
		calls.push(`${init?.method ?? 'GET'} ${url.pathname}`);
		if (url.pathname === '/api/v1/projects/default') {
			return Response.json(envelope({ id: 'project_1' }));
		}
		if (url.pathname === '/api/v1/runs/preview') return Response.json(envelope(preview));
		if (url.pathname === '/api/v1/runs') {
			submissions += 1;
			keys.push(new Headers(init?.headers).get('Idempotency-Key') ?? '');
			assert.equal(JSON.parse(String(init?.body)).preview_receipt, 'signed-preview-receipt');
			if (submissions === 1) {
				return Response.json(
					{ error: { code: 'CAPACITY_UNAVAILABLE', message: 'retry', retryable: true } },
					{ status: 503 }
				);
			}
			return Response.json(envelope(submission), { status: 202 });
		}
		if (url.pathname.endsWith('/events/stream')) {
			return new Response(': no new events\n\n', {
				headers: { 'content-type': 'text/event-stream' }
			});
		}
		if (url.pathname === '/api/v1/jobs/job_1') return Response.json(envelope(job()));
		if (url.pathname === '/api/v1/jobs/job_1/detail') {
			return Response.json(envelope({ artifacts: [{ id: 'artifact_1' }] }));
		}
		if (url.pathname === '/api/v1/artifacts/artifact_1/content') {
			return new Response('artifact');
		}
		throw new Error(`Unexpected request: ${url}`);
	};
	let submittedCall = -1;
	const stateChanges: Job['state'][] = [];
	const client = new ScientificRunsClient({
		baseUrl: 'https://biologics.unibiointelligence.com',
		accessToken: () => 'token',
		fetch: fetcher,
		sleep: async () => undefined
	});

	const result = await client.run(
		{ capability_id: 'abnumber.annotate' },
		{
			idempotencyKey: 'stable-key',
			downloadArtifacts: true,
			onSubmitted: () => {
				submittedCall = calls.length;
			},
			onStateChange: (job) => {
				stateChanges.push(job.state);
			}
		}
	);

	assert.deepEqual(keys, ['stable-key', 'stable-key']);
	assert.ok(submittedCall < calls.findIndex((call) => call === 'GET /api/v1/jobs/job_1') + 1);
	assert.equal(calls.filter((call) => call.endsWith('/api/v1/projects/default')).length, 1);
	assert.equal(result.jobs[0].state, 'succeeded');
	assert.deepEqual(stateChanges, ['succeeded']);
	assert.equal(new TextDecoder().decode(result.artifactContents.get('artifact_1')), 'artifact');
});

test('cancel uses the governed Job endpoint with caller-stable idempotency', async () => {
	const client = new ScientificRunsClient({
		baseUrl: 'https://example.test',
		accessToken: () => 'token',
		fetch: async (input, init) => {
			const url = new URL(String(input));
			assert.equal(url.pathname, '/api/v1/jobs/job_1/cancel');
			assert.equal(new Headers(init?.headers).get('Idempotency-Key'), 'cancel-key');
			assert.deepEqual(JSON.parse(String(init?.body)), { reason: 'user request' });
			return Response.json(envelope(job('cancel_requested', 'pending')));
		}
	});

	assert.equal(
		(await client.cancel('job_1', 'user request', 'cancel-key')).state,
		'cancel_requested'
	);
});

test('SSE failure falls back to Retry-After-aware polling', async () => {
	const states = [job('running', 'pending'), job()];
	const sleeps: number[] = [];
	const client = new ScientificRunsClient({
		baseUrl: 'https://example.test',
		accessToken: () => 'token',
		fetch: async (input) => {
			const url = new URL(String(input));
			if (url.pathname.endsWith('/events/stream')) return Response.json({ no: 'stream' });
			if (url.pathname === '/api/v1/jobs/job_1') {
				return Response.json(envelope(states.shift()), { headers: { 'Retry-After': '3' } });
			}
			throw new Error(`Unexpected request: ${url}`);
		},
		sleep: async (ms) => {
			sleeps.push(ms);
		}
	});

	assert.equal((await client.waitForJob('job_1', { maxPollMs: 2000 })).state, 'succeeded');
	assert.deepEqual(sleeps, [3000]);
});

for (const initialPollMs of [500, 0]) {
	test(`long polling keeps intervals bounded with ${initialPollMs} ms initial delay`, async () => {
		let polls = 0;
		const sleeps: number[] = [];
		const client = new ScientificRunsClient({
			baseUrl: 'https://example.test',
			accessToken: () => 'token',
			random: () => 0.95,
			fetch: async (input, init) => {
				assert.equal(new URL(String(input)).pathname, '/api/v1/jobs/job_1');
				assert.equal(init?.method ?? 'GET', 'GET');
				polls += 1;
				return Response.json(envelope(polls === 1101 ? job() : job('running', 'pending')));
			},
			sleep: async (ms) => {
				sleeps.push(ms);
			}
		});

		assert.equal(
			(await client.waitForJob('job_1', { useSse: false, initialPollMs, maxPollMs: 2000 })).state,
			'succeeded'
		);
		assert.equal(polls, 1101);
		assert.deepEqual(sleeps.slice(0, 3), initialPollMs ? [612.5, 1225, 1975] : [0, 0, 0]);
		assert.ok(sleeps.every((ms) => Number.isFinite(ms) && ms >= 0 && ms <= 2000));
		assert.equal(sleeps.at(-1), initialPollMs ? 1975 : 0);
	});
}

test('terminal execution and publication failures are typed', async () => {
	for (const [terminal, ErrorType] of [
		[job('failed', 'failed'), ExecutionError],
		[job('succeeded', 'failed'), PublicationError]
	] as const) {
		const client = new ScientificRunsClient({
			baseUrl: 'https://example.test',
			accessToken: () => 'token',
			fetch: async (input) => {
				const url = new URL(String(input));
				if (url.pathname === '/api/v1/jobs/job_1') return Response.json(envelope(terminal));
				throw new Error('SSE intentionally disabled');
			}
		});
		await assert.rejects(() => client.waitForJob('job_1', { useSse: false }), ErrorType);
	}
});

for (const mode of ['reconnect', 'cancelled', 'oversized'] as const) {
	test(`streams progress before close and handles ${mode}`, async () => {
		const seen: number[] = [];
		const cursors: Array<string | null> = [];
		const controller = new AbortController();
		const encoder = new TextEncoder();
		let polls = 0;
		let stopped = false;
		const client = new ScientificRunsClient({
			baseUrl: 'https://example.test',
			accessToken: () => 'token',
			sleep: async () => {},
			fetch: async (input, init) => {
				const url = new URL(String(input));
				if (!url.pathname.endsWith('/events/stream')) {
					assert.equal(init?.method ?? 'GET', 'GET');
					assert.equal(url.pathname, '/api/v1/jobs/job_1');
					polls++;
					return Response.json(envelope(job(mode === 'reconnect' && polls === 1 ? 'running' : 'succeeded')));
				}
				cursors.push(url.searchParams.get('after_sequence'));
				let chunk = 0;
				const stream = new ReadableStream<Uint8Array>({
					pull(streamController) {
						if (mode === 'oversized') {
							assert.equal(chunk++, 0, 'Reader must close before asking for more oversized data');
							streamController.enqueue(encoder.encode('data: ' + 'x'.repeat(1024 * 1024)));
						} else if (cursors.length === 2) {
							streamController.enqueue(encoder.encode('data: {"sequence":2}\n\ndata: {"sequence":3}\n\n'));
							streamController.close();
						} else {
							const parts = [
								'id: 1\r\ndata: {"seq',
								'uence":1}\r\n\r',
								'\ndata: {"sequence":',
								'2}\n\n'
							];
							if (chunk === 3) assert.deepEqual(seen, [1], 'First event must arrive before another read');
							if (chunk < parts.length) streamController.enqueue(encoder.encode(parts[chunk++]));
							else {
								assert.deepEqual(seen, [1, 2], 'Both events must arrive while the stream is open');
								streamController.error(new TypeError('synthetic disconnect'));
							}
						}
					},
					cancel() {
						stopped = true;
					}
				}, { highWaterMark: 0 });
				return new Response(stream, { headers: { 'content-type': 'text/event-stream' } });
			}
		});
		const wait = client.waitForJob('job_1', {
			signal: controller.signal,
			onEvent: (event) => {
				seen.push(event.sequence);
				if (mode === 'cancelled') controller.abort();
			}
		});
		if (mode === 'cancelled') {
			await assert.rejects(wait, { code: 'LOCAL_WAIT_CANCELLED' });
			assert.deepEqual([cursors, seen, polls, stopped], [['0'], [1], 0, true]);
		} else {
			assert.equal((await wait).state, 'succeeded');
			if (mode === 'reconnect') assert.deepEqual([cursors, seen, polls], [['0', '2'], [1, 2, 3], 2]);
			else assert.deepEqual([cursors, seen, polls, stopped], [['0'], [], 1, true]);
		}
	});
}

for (const useSse of [true, false]) {
	test(`a local deadline aborts a pending ${useSse ? 'event stream' : 'status read'}`, async () => {
		const paths: string[] = [];
		const client = new ScientificRunsClient({
			baseUrl: 'https://example.test',
			accessToken: () => 'token',
			fetch: async (input, init) => {
				paths.push(new URL(String(input)).pathname);
				const signal = init?.signal;
				assert.ok(signal);
				return new Promise<Response>((_, reject) => {
					signal.addEventListener('abort', () => reject(signal.reason), { once: true });
				});
			}
		});
		await assert.rejects(client.waitForJob('job_1', { useSse, timeoutMs: 30 }), {
			code: 'LOCAL_WAIT_TIMEOUT'
		});
		assert.deepEqual(paths, [useSse ? '/api/v1/jobs/job_1/events/stream' : '/api/v1/jobs/job_1']);
	});
}
