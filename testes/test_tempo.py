import json, os, subprocess, sys, time, unittest, urllib.request
class T(unittest.TestCase):
    def test_fluxo(self):
        env=dict(os.environ)
        proc=subprocess.Popen([sys.executable,'tempo.py'],
            cwd=os.path.join(os.path.dirname(__file__),'..'))
        try:
            time.sleep(1); B='http://localhost:8767'
            def post(p,d):
                req=urllib.request.Request(B+p,data=json.dumps(d).encode(),
                    headers={'Content-Type':'application/json'})
                return json.load(urllib.request.urlopen(req))
            post('/api/entry',{'client':'Bom','job':'Logo','seconds':3600,'received':300})
            post('/api/entry',{'client':'Ruim','job':'Site','seconds':36000,'received':500})
            r=json.load(urllib.request.urlopen(B+'/api/report'))
            self.assertEqual(r[0]['verdict'],'prejuizo')
            self.assertEqual(r[1]['per_hour'],300)
            csv=urllib.request.urlopen(B+'/api/export.csv').read().decode()
            self.assertIn('Bom;Logo',csv)
            man=json.load(urllib.request.urlopen(B+'/manifest.webmanifest'))
            self.assertEqual(man['name'],'TEMpro')
        finally:
            proc.terminate()
            f=os.path.join(os.path.dirname(__file__),'..','tempo-dados.json')
            if os.path.exists(f): os.remove(f)
if __name__=='__main__': unittest.main()
