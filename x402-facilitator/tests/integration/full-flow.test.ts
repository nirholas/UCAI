import { afterAll, beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { Hono } from 'hono';
import type { Address } from 'viem';
import { generatePrivateKey, privateKeyToAccount } from 'viem/accounts';

import type { PaymentRequirements, X402Payment } from '../../src/types/index.js';
import {
  USDC_BASE,
  signPayment,
  startRpcNode,
  toWirePayload,
  type RpcNode,
} from '../fixtures/chain.js';

/**
 * Drives the resource-server middleware against the facilitator's real
 * /verify and /settle routes, so the two halves of the wire contract are
 * exercised together. Signatures are real; the RPC node is a local endpoint
 * that serves the balance read and rejects transaction submission, which is
 * where each paid request is expected to stop.
 */

const MERCHANT: Address = '0x2222222222222222222222222222222222222222';
const ATTACKER: Address = '0x3333333333333333333333333333333333333333';
const PRICE = 20_000n;

const requirements: PaymentRequirements = {
  chainId: 8453,
  asset: USDC_BASE,
  payTo: MERCHANT,
  maxAmountRequired: PRICE,
};

const payer = privateKeyToAccount(generatePrivateKey());

let rpc: RpcNode;
let resource: Hono;
let handlerRuns = 0;

function pay(payment: X402Payment) {
  return resource.request('/paid', {
    headers: { 'x-402-payment': JSON.stringify(toWirePayload(payment)) },
  });
}

beforeAll(async () => {
  rpc = await startRpcNode(50_000_000n);

  process.env.FACILITATOR_PRIVATE_KEY = generatePrivateKey();
  process.env.BASE_RPC_URL = rpc.url;
  process.env.LOG_LEVEL = 'error';

  const { Facilitator } = await import('../../src/core/facilitator.js');
  const { loadConfig } = await import('../../src/config/env.js');
  const { createVerifyRoute } = await import('../../src/routes/verify.js');
  const { createSettleRoute } = await import('../../src/routes/settle.js');
  const { x402PaymentRequired } = await import('../../src/middleware/x402-resource-server.js');

  const facilitator = new Facilitator(loadConfig());
  const facilitatorApp = new Hono();
  facilitatorApp.route('/verify', createVerifyRoute(facilitator));
  facilitatorApp.route('/settle', createSettleRoute(facilitator));

  resource = new Hono();
  resource.use('/paid', x402PaymentRequired({
    facilitatorUrl: 'http://facilitator.test',
    paymentRequirements: requirements,
    fetchFn: (input, init) => Promise.resolve(facilitatorApp.request(input as string, init)),
  }));
  resource.get('/paid', (c) => {
    handlerRuns += 1;
    return c.json({ ok: true });
  });
}, 120_000);

afterAll(async () => {
  await rpc.close();
});

beforeEach(() => {
  rpc.methods.length = 0;
  handlerRuns = 0;
});

describe('resource middleware against the facilitator routes', () => {
  it('passes verification and reaches settlement for a matching signed payment', async () => {
    const response = await pay(await signPayment(payer, { to: MERCHANT, value: PRICE }));

    const body = (await response.json()) as { error: string; errorReason: string };
    expect(response.status).toBe(402);
    expect(body.error).toBe('Payment settlement failed');
    expect(body.errorReason).toContain('transferWithAuthorization');
    expect(rpc.methods).toContain('eth_call');
    expect(handlerRuns).toBe(0);
  });

  it('rejects a signed payment addressed to someone other than payTo', async () => {
    const response = await pay(await signPayment(payer, { to: ATTACKER, value: PRICE }));

    expect(response.status).toBe(402);
    expect(await response.json()).toEqual({
      error: 'Payment verification failed',
      valid: false,
      isValid: false,
      invalidReason: 'Recipient mismatch',
    });
    expect(rpc.methods).toEqual([]);
    expect(handlerRuns).toBe(0);
  });

  it('rejects a payment whose signature was made by a different key', async () => {
    const stranger = privateKeyToAccount(generatePrivateKey());
    const signed = await signPayment(stranger, { to: MERCHANT, value: PRICE });
    const forged: X402Payment = {
      ...signed,
      authorization: { ...signed.authorization, from: payer.address },
    };

    const response = await pay(forged);

    const body = (await response.json()) as { error: string; invalidReason: string };
    expect(response.status).toBe(402);
    expect(body.error).toBe('Payment verification failed');
    expect(body.invalidReason).toContain('Invalid signature');
    expect(handlerRuns).toBe(0);
  });

  it('rejects an authorization that has already expired', async () => {
    const past = BigInt(Math.floor(Date.now() / 1000)) - 30n;

    const response = await pay(
      await signPayment(payer, { to: MERCHANT, value: PRICE, validBefore: past }),
    );

    expect(response.status).toBe(402);
    expect(await response.json()).toEqual({
      error: 'Payment verification failed',
      valid: false,
      isValid: false,
      invalidReason: 'Authorization has expired',
    });
    expect(handlerRuns).toBe(0);
  });
});
