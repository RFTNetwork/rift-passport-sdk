import test from 'node:test';
import assert from 'node:assert/strict';
import { RFTPassportClient, RFTPassportError } from './rft-passport.mjs';
const key = 'synthetic-test-key-not-live-000';
const client = new RFTPassportClient({partnerApiKey:key});

test('public requests omit key', async (t) => {
  const mock = t.mock.method(globalThis,'fetch',async () => Response.json({}));
  await client.contract(); await client.jwks();
  for (const call of mock.mock.calls) {
    assert.equal(call.arguments[1].headers['X-RFT-Partner-Key'],undefined);
    assert.equal(call.arguments[1].redirect,'error');
  }
});
test('verification policy and authentication',async(t)=>{
  const mock=t.mock.method(globalThis,'fetch',async()=>Response.json({valid:true,eligible:true}));
  assert.equal((await client.verify('test-credential',{min_score:70})).eligible,true);
  const [url,opts]=mock.mock.calls[0].arguments;
  assert.equal(url,'https://riftapp.click/api/partner/v1/passport/verify');
  assert.equal(opts.headers['X-RFT-Partner-Key'],key);
  assert.equal(JSON.parse(opts.body).policy.min_score,70);
});
test('reject malformed or inconsistent responses',async(t)=>{
  const mock=t.mock.method(globalThis,'fetch',async()=>Response.json({valid:false,eligible:true}));
  await assert.rejects(client.verify('test-credential'),RFTPassportError);
  mock.mock.mockImplementation(async()=>Response.json({valid:true,eligible:'true'}));
  await assert.rejects(client.verify('test-credential'),RFTPassportError);
});
test('HTTP errors and failed transport',async(t)=>{
  const mock=t.mock.method(globalThis,'fetch',async()=>new Response('private response',{status:403}));
  await assert.rejects(client.verify('test-credential'),e=>e.status===403&&!e.message.includes('private response'));
  mock.mock.mockImplementation(async()=>{throw new Error('redirect');});
  await assert.rejects(client.verify('test-credential'),RFTPassportError);
});
test('input guards',async()=>{
  assert.throws(()=>new RFTPassportClient({baseUrl:'https://example.invalid/api'}));
  await assert.rejects(new RFTPassportClient().verify('test-credential'));
  await assert.rejects(client.verify(' '));
});
