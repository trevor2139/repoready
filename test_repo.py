import unittest
from tempfile import TemporaryDirectory
from repoready import Path, audit

class Test(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
    def add(self, name, text='test'):
        path = self.root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(text)
    def found(self):
        return {k for k,v,_ in audit(self.root) if v}
    def test_complete(self):
        for name in ['LICENSE','tests/x.spec.ts','.github/workflows/a.yml','NEWS','VERSION']:
            self.add(name)
        self.add('README.md','Quick start')
        self.assertEqual(len(self.found()),7)
    def test_invalid(self):
        self.assertRaises(ValueError,audit,self.root/'missing')
    def test_ignore(self):
        self.add('vendor/test_a.py')
        self.add('LICENSE','')
        self.add('package.json','{bad')
        self.assertFalse(self.found())
    def test_partial(self):
        self.add('package.json','{"version":"1.0.0"}')
        self.add('Readme.rst')
        self.assertEqual(self.found(),{'README','Version'})
