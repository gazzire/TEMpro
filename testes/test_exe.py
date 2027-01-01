import os, runpy, sys, tempfile, unittest
from unittest import mock

PROGRAMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tempo.py')


class Exe(unittest.TestCase):
    def test_dados_ficam_ao_lado_do_exe(self):
        with tempfile.TemporaryDirectory() as pasta:
            with mock.patch.object(sys, 'frozen', True, create=True), \
                 mock.patch.object(sys, 'executable', os.path.join(pasta, 'TEMpro.exe')):
                nomes = runpy.run_path(PROGRAMA)
            self.assertEqual(os.path.dirname(nomes['STATE_FILE']), os.path.abspath(pasta))


if __name__ == '__main__':
    unittest.main()
