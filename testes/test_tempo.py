import json, os, socket, subprocess, sys, tempfile, time, unittest, urllib.request

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def porta_livre():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


class T(unittest.TestCase):
    def test_fluxo(self):
        real = os.path.join(RAIZ, 'tempo-dados.json')
        antes = open(real, 'rb').read() if os.path.exists(real) else None
        porta = porta_livre()
        with tempfile.TemporaryDirectory() as pasta:
            env = dict(os.environ, TEMPRO_PORT=str(porta),
                       TEMPRO_DADOS=os.path.join(pasta, 'dados.json'))
            proc = subprocess.Popen([sys.executable, 'tempo.py'], cwd=RAIZ, env=env,
                                    stdout=subprocess.DEVNULL)
            try:
                time.sleep(1); B = 'http://127.0.0.1:%d' % porta

                def post(p, d):
                    req = urllib.request.Request(B+p, data=json.dumps(d).encode(),
                        headers={'Content-Type': 'application/json'})
                    return json.load(urllib.request.urlopen(req))
                post('/api/entry', {'client': 'Bom', 'job': 'Logo', 'seconds': 3600, 'received': 300})
                post('/api/entry', {'client': 'Ruim', 'job': 'Site', 'seconds': 36000, 'received': 500})
                r = json.load(urllib.request.urlopen(B+'/api/report'))
                self.assertEqual(r[0]['verdict'], 'prejuizo')
                self.assertEqual(r[1]['per_hour'], 300)
                csv = urllib.request.urlopen(B+'/api/export.csv').read().decode()
                self.assertIn('Bom;Logo', csv)
                man = json.load(urllib.request.urlopen(B+'/manifest.webmanifest'))
                self.assertEqual(man['name'], 'TEMpro')
            finally:
                proc.terminate()
                proc.wait()
        depois = open(real, 'rb').read() if os.path.exists(real) else None
        self.assertEqual(antes, depois, 'o teste mexeu nos dados reais')


if __name__ == '__main__':
    unittest.main()
