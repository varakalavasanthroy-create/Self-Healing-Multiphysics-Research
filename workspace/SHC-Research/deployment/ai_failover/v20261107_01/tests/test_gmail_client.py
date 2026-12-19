import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_gmail_client import client_data,CALLBACK,SCOPE


class GmailClientTests(unittest.TestCase):
    def fixture(self):
        return {'web':{'client_id':'CONTROLLED_TEST.apps.googleusercontent.com',
            'client_secret':'SYNTHETIC_NOT_A_CREDENTIAL','redirect_uris':[CALLBACK]}}
    def test_send_only_scope(self):
        self.assertEqual(client_data(self.fixture(),CALLBACK)['enabledScopes'],SCOPE)
    def test_desktop_client_rejected(self):
        with self.assertRaises(ValueError):client_data({'installed':self.fixture()['web']},CALLBACK)
    def test_public_or_mismatched_callback_rejected(self):
        d=self.fixture();d['web']['redirect_uris']=['https://example.com/callback']
        with self.assertRaises(ValueError):client_data(d,CALLBACK)
        with self.assertRaises(ValueError):client_data(self.fixture(),'http://localhost:5678/rest/oauth2-credential/callback')
    def test_missing_secret_rejected(self):
        d=self.fixture();del d['web']['client_secret']
        with self.assertRaises(ValueError):client_data(d,CALLBACK)


if __name__=='__main__':unittest.main()
