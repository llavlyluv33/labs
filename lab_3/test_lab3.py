import unittest
from lab3 import *
import tempfile


class TestAll(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def test_task1(self):
        info = task1('a.txt')
        self.assertTrue(os.path.exists('a.txt'))
        self.assertTrue(int(info['size']) > 0)

    def test_task2(self):
        task1('b.txt')
        info = task2('b.txt')
        self.assertTrue(os.path.exists(info['moved']))

    def test_proc(self):
        pids = [p for p, _ in list_processes()]
        self.assertIn(os.getpid(), pids)

    def test_env(self):
        set_env('X', '1')
        self.assertIn('X', envs())

    def test_sys(self):
        self.assertIn('os', sys_info())
