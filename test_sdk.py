import io
import json
import unittest
import urllib.error
from unittest.mock import patch
from rft_passport import RFTPassportClient, PassportPolicy, RFTPassportError, RFTPassportHTTPError

class SDKTests(unittest.TestCase):
    def setUp(self):
        self.key = 'synthetic-test-key-not-live-000'
        self.client = RFTPassportClient(partner_api_key=self.key)

    def test_public_no_secret(self):
        for method, suffix in [(self.client.contract, '/partner/v1/passport/contract'), (self.client.jwks, '/passport/credential/jwks.json')]:
            with patch.object(self.client._opener, 'open', return_value=io.BytesIO(b'{}')) as mocked:
                self.assertEqual(method(), {})
                req = mocked.call_args.args[0]
                self.assertTrue(req.full_url.endswith(suffix))
                self.assertNotIn('x-rft-partner-key', {k.lower() for k,v in req.header_items()})

    def test_verify(self):
        with patch.object(self.client._opener, 'open', return_value=io.BytesIO(b'{"valid":true,"eligible":true}')) as mocked:
            self.assertTrue(self.client.verify('test-credential', PassportPolicy(min_score=70))['eligible'])
            req = mocked.call_args.args[0]
            self.assertEqual(req.get_method(), 'POST')
            self.assertEqual({k.lower():v for k,v in req.header_items()}['x-rft-partner-key'], self.key)
            self.assertEqual(json.loads(req.data)['policy']['min_score'],70)

    def test_bad_responses(self):
        for data in [b'[]', b'not-json', b'{"valid":false,"eligible":true}', b'{"valid":true,"eligible":"true"}']:
            with patch.object(self.client._opener, 'open', return_value=io.BytesIO(data)):
                with self.assertRaises(RFTPassportError): self.client.verify('test-credential')

    def test_redirect_error(self):
        with patch.object(self.client._opener, 'open', side_effect=urllib.error.HTTPError('https://riftapp.click/api',302,'redirect',{},None)):
            with self.assertRaises(RFTPassportHTTPError) as raised: self.client.verify('test-credential')
            self.assertEqual(raised.exception.status,302)
        handler = next(h for h in self.client._opener.handlers if type(h).__name__ == '_NoRedirect')
        self.assertIsNone(handler.redirect_request(None,None,302,'',{},'https://example.invalid'))

    def test_input_guards(self):
        with self.assertRaises(ValueError): RFTPassportClient(base_url='http://riftapp.click/api')
        with self.assertRaises(ValueError): RFTPassportClient(base_url='https://example.invalid/api')
        with self.assertRaises(ValueError): RFTPassportClient().verify('test-credential')
        with self.assertRaises(ValueError): self.client.verify(' ')
