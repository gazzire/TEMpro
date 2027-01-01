import json, os, sys, tempfile, threading, unittest, urllib.error, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tempo


class SemRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


class Acesso(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.antes = tempo.STATE_FILE, tempo.STATE
        tempo.STATE_FILE = os.path.join(self.pasta.name, 'dados.json')
        tempo.STATE = {"target": 100.0, "entries": [], "running": None, "chave": "segredo"}
        self.srv = tempo.ThreadingHTTPServer(('127.0.0.1', 0), tempo.Handler)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = 'http://127.0.0.1:%d' % self.srv.server_port

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        tempo.STATE_FILE, tempo.STATE = self.antes
        self.pasta.cleanup()

    def pede(self, caminho, dados=None, **cabecalhos):
        req = urllib.request.Request(self.base + caminho, data=dados, headers=cabecalhos)
        try:
            r = urllib.request.build_opener(SemRedirect).open(req, timeout=5)
        except urllib.error.HTTPError as e:
            r = e
        with r:
            return r.status, r.headers, r.read().decode()

    def test_rede_precisa_da_chave(self):
        rede = {'Host': '192.168.0.9:8767'}
        corpo = json.dumps({'client': 'x', 'seconds': 1}).encode()
        tipo = {'Content-Type': 'application/json'}
        self.assertEqual(self.pede('/api/entries', **rede)[0], 403)
        self.assertEqual(self.pede('/api/entry', corpo, **rede, **tipo)[0], 403)
        self.assertEqual(self.pede('/?chave=errada', **rede)[0], 403)
        status, cab, _ = self.pede('/?chave=segredo', **rede)
        self.assertEqual(status, 303)
        cookie = cab['Set-Cookie'].split(';')[0]
        self.assertEqual(self.pede('/api/entry', corpo, Cookie=cookie, **rede, **tipo)[0], 200)
        self.assertEqual(len(tempo.STATE['entries']), 1)

    def test_proprio_computador_nao_precisa(self):
        self.assertEqual(self.pede('/api/report')[0], 200)

    def test_outro_site_nao_grava(self):
        status = self.pede('/api/target', b'{"target":1}', **{'Content-Type': 'text/plain'})[0]
        self.assertEqual(status, 403)
        self.assertEqual(tempo.STATE['target'], 100.0)

    def test_chave_nao_aparece_no_relatorio(self):
        self.assertNotIn('segredo', self.pede('/api/report')[2])

    def test_nome_de_cliente_escapado(self):
        self.assertIn('esc(c.client)', tempo.PAGE)


if __name__ == '__main__':
    unittest.main()
