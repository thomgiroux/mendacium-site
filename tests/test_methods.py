from psyop2.methods.parse import parse,copied
from psyop2.methods.evaluate import contrast
from psyop2.methods.design import named
from psyop2.extraction.engine import records
import unittest
class MethodTests(unittest.TestCase):
    def test_shape(self):
        a='["France","2020","exports"]'
        self.assertEqual(parse([a,'stop'],'array'),(True,('France','2020','exports')))
        for t in [a,'output '+a]:
            self.assertEqual(parse([t,'stop'],'named'),(False,('France','2020','exports')))
        self.assertEqual(parse([a+a,'stop'],'named'),(False,None))
    def test_fields(self):
        self.assertEqual(parse(['{"time":"","entity":"EU","measure":"debt"}','stop'],'named'),(True,('EU','','debt')))
        self.assertFalse(copied(('EU','2050','debt'),'EU debt rose.'))
        self.assertEqual(parse(['["EU",null,"debt"]','stop'],'array'),(False,None))
    def test_pair(self):
        self.assertEqual(contrast([dict(id=1,semantic=False)],[dict(id=1,semantic=True)]),dict(gain=1,loss=0))
    def test_prompt(self):
        p=named(list(records("Rates fell from 10% to 8%."))[1])
        self.assertIn("10% to [8%]",p)
