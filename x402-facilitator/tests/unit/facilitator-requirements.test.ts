import { afterAll, beforeAll, beforeEach, describe, expect, it } from 'vitest';
import type { Address } from 'viem';
import { generatePrivateKey, privateKeyToAccount } from 'viem/accounts';

import type { Facilitator as FacilitatorClass } from '../../src/core/facilitator.js';
import type { PaymentRequirements } from '../../src/types/index.js';
import { USDC_BASE, startRpcNode, signPayment as sign, type RpcNode } from '../fixtures/chain.js';

/**
 * Regression coverage for issue #6: Facilitator.verify dropped the resource
 * server's requirements, so a correctly signed authorization for the wrong
 * recipient, amount, asset or chain verified and went on to settlement.
 *
 * Signatures here are real EIP-712 signatures. The only stand-in is the RPC
 * node: a local JSON-RPC endpoint that answers the balanceOf read and records
 * every method the facilitator calls.
 */

const MERCHANT: Address = '0x2222222222222222222222222222222222222222';
const ATTACKER: Address = '0x3333333333333333333333333333333333333333';
const PRICE = 1_000_000n;

const payer = privateKeyToAccount(generatePrivateKey());

let rpc: RpcNode;
let facilitator: FacilitatorClass;

function signPayment(overrides?: { to?: Address; value?: bigint }) {
  return sign(payer, { to: overrides?.to ?? MERCHANT, value: overrides?.value ?? PRICE });
}

function requirements(overrides?: Partial<PaymentRequirements>): PaymentRequirements {
  return {
    chainId: 8453,
    asset: USDC_BASE,
    payTo: MERCHANT,
    maxAmountRequired: PRICE,
    ...overrides,
  };
}

beforeAll(async () => {
  rpc = await startRpcNode(50_000_000n);

  process.env.FACILITATOR_PRIVATE_KEY = generatePrivateKey();
  process.env.BASE_RPC_URL = rpc.url;
  process.env.LOG_LEVEL = 'error';

  const { Facilitator } = await import('../../src/core/facilitator.js');
  const { loadConfig } = await import('../../src/config/env.js');
  facilitator = new Facilitator(loadConfig());
}, 120_000);

afterAll(async () => {
  await rpc.close();
});

beforeEach(() => {
  rpc.methods.length = 0;
});

describe('Facilitator.verify binds the payment to the resource requirements', () => {
  it('accepts a signed payment that matches the requirements', async () => {
    const result = await facilitator.verify(await signPayment(), requirements());

    expect(result).toEqual({ valid: true, isValid: true, payer: payer.address });
  });

  it('rejects a signed payment addressed to someone other than payTo', async () => {
    const payment = await signPayment({ to: ATTACKER });

    const result = await facilitator.verify(payment, requirements());

    expect(result).toEqual({ valid: false, isValid: false, invalidReason: 'Recipient mismatch' });
  });

  it('rejects a signed payment for less than maxAmountRequired', async () => {
    const payment = await signPayment({ value: 1n });

    const result = await facilitator.verify(payment, requirements());

    expect(result).toEqual({
      valid: false,
      isValid: false,
      invalidReason: 'Insufficient payment amount',
    });
  });

  it('rejects a payment for a different asset than the one required', async () => {
    const result = await facilitator.verify(
      await signPayment(),
      requirements({ asset: '0x4444444444444444444444444444444444444444' }),
    );

    expect(result).toEqual({ valid: false, isValid: false, invalidReason: 'Asset mismatch' });
  });

  it('rejects a payment on a different chain than the one required', async () => {
    const result = await facilitator.verify(await signPayment(), requirements({ chainId: 42161 }));

    expect(result).toEqual({ valid: false, isValid: false, invalidReason: 'Chain ID mismatch' });
  });

  it('rejects a payment once the requirements have expired', async () => {
    const expired = Math.floor(Date.now() / 1000) - 60;

    const result = await facilitator.verify(await signPayment(), requirements({ expiry: expired }));

    expect(result).toEqual({
      valid: false,
      isValid: false,
      invalidReason: 'Payment requirement expired',
    });
  });
});

describe('Facilitator.settle refuses to move funds for a mismatched payment', () => {
  it('returns the mismatch and never contacts the chain', async () => {
    const payment = await signPayment({ to: ATTACKER });

    const result = await facilitator.settle(payment, requirements());

    expect(result).toEqual({
      success: false,
      errorReason: 'Verification failed: Recipient mismatch',
    });
    expect(rpc.methods).toEqual([]);
  });
});
