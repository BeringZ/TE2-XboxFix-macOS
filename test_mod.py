"""Local tests using the verified original. No game writes."""
import unittest,json,copy
import UnityPy
from mod import BACK,HERE,generate,sha,BASE
def definition(data):
    return next(o for o in UnityPy.load(data).objects if o.path_id==165).read_typetree()
class LocalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'defaults.json').read_text())
        cls.raw=BACK.read_bytes()
    def test_variant(self):
        self.assertEqual(sha(self.raw),BASE)
        before=definition(self.raw)
        result=generate(self.raw,self.cfg)
        after=definition(result)
        variants=after['osx']['variants']
        self.assertEqual([v['matchingCriteria']['buttonCount'] for v in variants],[10,15,16])
        for v in variants[1:]:
            m=v['matchingCriteria']
            self.assertEqual((m['vendorId'],m['productId'],m['hatCount']),([1118],[2835],1))
            b=v['elements']['buttons']
            self.assertEqual([x['sourceButton'] for x in b[:10]],[0,1,3,4,6,7,10,11,13,14])
            self.assertEqual([x['sourceHatDirection'] for x in b[10:]],[0,1,2,3])
            self.assertEqual(v['elements']['axes'],variants[0]['elements']['axes'])
        del variants[1:]
        self.assertEqual(before,after)
    def test_options(self):
        cfg=copy.deepcopy(self.cfg)
        cfg.update(right_y_center=-0.35,right_y_deadzone=0.15,swap_triggers=True)
        cfg['buttons'].update(A=1,B=0)
        v=definition(generate(self.raw,cfg))['osx']['variants'][1]['elements']
        self.assertEqual(v['buttons'][0]['sourceButton'],1)
        self.assertAlmostEqual(v['axes'][3]['axisZero'],-0.35)
        self.assertAlmostEqual(v['axes'][3]['axisDeadZone'],0.15)
        self.assertEqual([a['sourceOtherAxis'] for a in v['axes'][4:]],[1,0])
    def test_refuse(self):
        cfg=copy.deepcopy(self.cfg)
        cfg['buttons']['A']=1
        with self.assertRaises(SystemExit):generate(self.raw,cfg)
        with self.assertRaises(SystemExit):generate(b'unknown',self.cfg)
if __name__=='__main__':unittest.main()
