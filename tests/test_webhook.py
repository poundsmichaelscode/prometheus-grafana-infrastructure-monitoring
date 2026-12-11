"""Real HTTP contract test against the notification sink, not Alertmanager itself."""
import importlib.util, json, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
from contextlib import redirect_stdout
from io import StringIO
spec=importlib.util.spec_from_file_location('webhook',Path(__file__).resolve().parents[1]/'monitoring/webhook/server.py')
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
class WebhookTests(unittest.TestCase):
    def setUp(self):
        self.server=ThreadingHTTPServer(('127.0.0.1',0),module.Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.base=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join()
    def post(self,data):
        return urllib.request.urlopen(urllib.request.Request(self.base+'/alerts',data=data,headers={'Content-Type':'application/json'}),timeout=3)
    def test_health(self):
        with urllib.request.urlopen(self.base+'/health',timeout=3) as r: self.assertEqual(r.read(),b'ok')
    def test_notification_contract(self):
        output=StringIO()
        with redirect_stdout(output):
            with self.post(json.dumps({'alerts':[{'status':'firing','labels':{'alertname':'UnitTestOnly','severity':'warning'}}]}).encode()) as r:
                self.assertEqual(r.status,204)
        self.assertEqual(json.loads(output.getvalue())['labels']['alertname'],'UnitTestOnly')
    def test_invalid_payload(self):
        with self.assertRaises(urllib.error.HTTPError) as error: self.post(b'not-json')
        self.assertEqual(error.exception.code,400)
if __name__=='__main__': unittest.main(verbosity=2)
