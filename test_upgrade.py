import unittest
from memory_engine import validate, merge, retrieve
class MemoryTests(unittest.TestCase):
    def test_grounded(self):
        self.assertEqual(validate('[{"fact":"Likes chess","evidence":"I like chess"}]',[{'role':'user','content':'I like chess'}]),['Likes chess'])
    def test_reject_assistant(self):
        self.assertEqual(validate('[{"fact":"Likes chess","evidence":"I like chess"}]',[{'role':'assistant','content':'I like chess'}]),[])
    def test_bad_json(self):
        self.assertEqual(validate('NONE',[]),[])
    def test_merge(self):
        self.assertEqual(merge(['NONE','Likes chess'],['likes chess']),['likes chess'])
    def test_retrieve(self):
        self.assertEqual(retrieve(['Likes chess','Studies Python'],'What about chess?'),['Likes chess'])
if __name__ == '__main__': unittest.main()
