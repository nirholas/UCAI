import { describe, expect, it } from 'vitest';
import { domainSeparator } from 'viem';

import { CHAIN_CONFIGS } from '../../src/config/chains.js';
import { getTokenDomain } from '../../src/config/tokens.js';

/**
 * DOMAIN_SEPARATOR() as returned by each USDC contract, read from the chain
 * on 2026-12-04 with eth_call (selector 0x3644e515). A payer signs against
 * this separator, so the facilitator's registry has to reproduce it exactly
 * or every signature on that chain fails verification.
 */
const ON_CHAIN_DOMAIN_SEPARATOR = {
  ethereum: '0x06c37168a7db5138defc7866392bb87a741f9b3d104deb5094588ce041cae335',
  base: '0x02fa7265e7c5d81118673727957699e4d68f74cd74b7db77da710fe8a2c7834f',
  baseSepolia: '0x71f17a3b2ff373b803d70a5a07c046c1a2bc8e89c09ef722fcb047abe94c9818',
  arbitrum: '0x08d11903f8419e68b1b8721bcbe2e9fc68569122a77ef18c216f10b3b5112c78',
  arbitrumSepolia: '0x85944e1292d007732838d6eadfa67589b78ffcededbd4df60488d0af251308bb',
} as const;

describe('getTokenDomain', () => {
  it.each(Object.entries(ON_CHAIN_DOMAIN_SEPARATOR))(
    'reproduces the USDC domain separator deployed on %s',
    (network, expected) => {
      const chain = CHAIN_CONFIGS[network];

      const domain = getTokenDomain(chain.usdcAddress, chain.chainId);

      expect(domainSeparator({ domain })).toBe(expected);
    },
  );
});
