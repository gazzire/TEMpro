import os, shutil, subprocess, unittest


@unittest.skipUnless(shutil.which('node'), 'precisa do node')
class Relogio(unittest.TestCase):
    def test_sobrevive_a_recarregar(self):
        js = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'relogio.js')
        r = subprocess.run(['node', js], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == '__main__':
    unittest.main()
