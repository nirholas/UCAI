import { createServer } from 'node:http';
import type { AddressInfo } from 'node:net';

import type { Address, Hex, PrivateKeyAccount } from 'viem';

import { getTokenDomain } from '../../src/config/tokens.js';
import type { X402Payment } from '../../src/types/index.js';

export const USDC_BASE: Address = '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913';

interface RpcRequest {
  id: number;
  method: string;
}

export interface RpcNode {
  url: string;
  /** Every JSON-RPC method the code under test called, in order. */
  methods: string[];
  close(): Promise<void>;
}

/**
 * Start a local JSON-RPC endpoint that reports Base's chain id and answers
 * every eth_call (the verifier's balanceOf read) with `balance`. Any other
 * method gets a JSON-RPC "method not available" error, so a test notices if
 * the facilitator tries to submit a transaction.
 */
export async function startRpcNode(balance: bigint): Promise<RpcNode> {
  const methods: string[] = [];

  const answer = (request: RpcRequest) => {
    methods.push(request.method);
    if (request.method === 'eth_chainId') {
      return { jsonrpc: '2.0', id: request.id, result: '0x2105' };
    }
    if (request.method === 'eth_call') {
      return {
        jsonrpc: '2.0',
        id: request.id,
        result: `0x${balance.toString(16).padStart(64, '0')}`,
      };
    }
    return {
      jsonrpc: '2.0',
      id: request.id,
      error: { code: -32601, message: `Method ${request.method} not available` },
    };
  };

  const server = createServer((req, res) => {
    let body = '';
    req.on('data', (chunk) => {
      body += chunk;
    });
    req.on('end', () => {
      const parsed = JSON.parse(body) as RpcRequest | RpcRequest[];
      const payload = Array.isArray(parsed) ? parsed.map(answer) : answer(parsed);
      res.setHeader('Content-Type', 'application/json');
      res.end(JSON.stringify(payload));
    });
  });
  await new Promise<void>((resolve) => server.listen(0, '127.0.0.1', resolve));

  return {
    url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`,
    methods,
    close: () => new Promise<void>((resolve) => server.close(() => resolve())),
  };
}

/**
 * Build a Base USDC payment carrying a real EIP-712 signature from `payer`.
 */
export async function signPayment(
  payer: PrivateKeyAccount,
  fields: { to: Address; value: bigint; validBefore?: bigint },
): Promise<X402Payment> {
  const now = BigInt(Math.floor(Date.now() / 1000));
  const authorization = {
    from: payer.address,
    to: fields.to,
    value: fields.value,
    validAfter: now - 60n,
    validBefore: fields.validBefore ?? now + 600n,
    nonce: `0x${'07'.repeat(32)}` as Hex,
  };
  const signature = await payer.signTypedData({
    domain: getTokenDomain(USDC_BASE, 8453),
    types: {
      TransferWithAuthorization: [
        { name: 'from', type: 'address' },
        { name: 'to', type: 'address' },
        { name: 'value', type: 'uint256' },
        { name: 'validAfter', type: 'uint256' },
        { name: 'validBefore', type: 'uint256' },
        { name: 'nonce', type: 'bytes32' },
      ],
    },
    primaryType: 'TransferWithAuthorization',
    message: authorization,
  });
  return { chainId: 8453, token: USDC_BASE, authorization, signature };
}

/** Wire form of a payment, as a client puts it in the x-402-payment header. */
export function toWirePayload(payment: X402Payment) {
  return {
    x402Version: 1,
    chainId: payment.chainId,
    asset: payment.token,
    authorization: {
      from: payment.authorization.from,
      to: payment.authorization.to,
      value: payment.authorization.value.toString(),
      validAfter: payment.authorization.validAfter.toString(),
      validBefore: payment.authorization.validBefore.toString(),
      nonce: payment.authorization.nonce,
    },
    signature: payment.signature,
  };
}
