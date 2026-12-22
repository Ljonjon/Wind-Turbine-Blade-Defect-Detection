import unittest,json
from blade import *
class TestKit(unittest.TestCase):
    def test_samples(self):
        files=list((ROOT/'samples/results').glob('*.json'))
        self.assertEqual(len(files),5)
        self.assertEqual({r[3] for f in files for r in convert(from_file(f))},set(NAMES))
    def test_two_boxes(self):
        obj=from_file(ROOT/'samples/results/oil-leakage.json')
        self.assertEqual([len(annotated_rows(obj,s)) for s in [.25,.70,.9]],[2,1,0])
    def test_equal(self):
        obj=from_file(SAMPLE)
        self.assertEqual(len(annotated_rows(obj,.81012)),1)
    def test_joint(self):
        self.assertFalse(decision([dict(class_id=2,name='oil leakage')],.5,.5)['classifier_erosion'])
        self.assertTrue(decision([],.51,.5)['classifier_erosion'])
    def test_stats(self):
        r,w=stats(BATCH,.5)
        self.assertEqual([r[k] for k in ('n','tp','tn','fp','fn')],[269,20,244,2,3])
        self.assertEqual(len(w),5)
        self.assertAlmostEqual(r['roc_auc'],.99734889)
    def test_lower(self):
        r,w=stats(BATCH,.35)
        self.assertEqual((r['fn'],r['fp'],r['review']),(2,3,24))
    def test_bounds(self):
        obj=from_file(SAMPLE)
        obj['boxes'][0]['xyxy'][0]=-1
        with self.assertRaises(ValueError):convert(obj)
    def test_names(self):
        obj=from_file(SAMPLE)
        obj['boxes'][0]['name']='erosion'
        with self.assertRaises(ValueError):convert(obj)
    def test_blank(self):
        obj=from_file(SAMPLE)
        obj.update(count=0,boxes=[])
        self.assertEqual(convert(obj),[])
    def test_unsafe(self):
        self.assertFalse(safe_name('=bad.jpg'))
if __name__=='__main__':unittest.main()
