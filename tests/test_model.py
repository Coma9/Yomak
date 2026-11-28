import json,sys,tempfile,unittest
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app/src/main/python'))
from model import Store,money

class ModelTests(unittest.TestCase):
 def setUp(self): self.s=Store(':memory:')
 def tearDown(self): self.s.db.close()
 def test_exact_money_and_arabic_numbers(self):
  self.assertEqual(money('٠٫٢٩'),29)
  self.s.transaction('Income','مرتب','100.10','Salary','2026-11-01')
  self.s.transaction('Expense','أكل','0.29','Food','2026-11-02')
  self.assertEqual(self.s.totals('2026-11'),(10010,29))
  for v in ['-1','0','NaN','Infinity','1.001','abc']:
   with self.assertRaises(ValueError): money(v)
 def test_task_edit_complete_delete_and_date_validation(self):
  i=self.s.task('مذاكرة','2026-11-28','9:30','High')
  self.s.toggle_task(i)
  self.assertEqual(self.s.tasks('2026-11-28')[0]['done'],1)
  self.s.task('مشي','2026-11-29','','Low',row_id=i)
  self.assertEqual(self.s.tasks('2026-11-28'),[])
  self.s.delete('tasks',i)
  self.assertEqual(self.s.tasks('2026-11-29'),[])
  with self.assertRaises(ValueError): self.s.task('x','2026-02-30','','Normal')
  with self.assertRaises(ValueError): self.s.task('x','2026-02-28','25:00','Normal')
 def test_salary_clamps_and_is_idempotent_even_after_delete(self):
  self.s.save_salary('5000','2024-01-31','مرتب')
  self.assertEqual(self.s.post_salary(date(2024,3,30)),2)
  rows=self.s.rows('SELECT * FROM transactions ORDER BY day')
  self.assertEqual([r['day'] for r in rows],['2024-01-31','2024-02-29'])
  self.s.delete('transactions',rows[1]['id'])
  self.assertEqual(self.s.post_salary(date(2024,3,30)),0)
  self.assertEqual(self.s.post_salary(date(2024,3,31)),1)
 def test_salary_future_and_disabled(self):
  self.s.save_salary('100','2026-12-01','مرتب')
  self.assertEqual(self.s.post_salary(date(2026,11,28)),0)
  self.s.save_salary('100','2026-12-01','مرتب',False)
  self.assertEqual(self.s.post_salary(date(2027,1,1)),0)
 def test_goal_progress_and_invalid_values(self):
  i=self.s.goal('قراءة','12','2','كتب','2026-12-31')
  self.s.goal('قراءة','12','15','كتب','2026-12-31',row_id=i)
  self.assertEqual(self.s.rows('SELECT * FROM goals')[0]['current'],'15')
  for n in ['NaN','-1','Infinity']:
   with self.assertRaises(ValueError): self.s.goal('a','10',n,'b','')
 def seed(self):
  self.s.set_currency('ج.م')
  self.s.task('مذاكرة','2026-11-28','09:30','High')
  self.s.transaction('Expense','أكل','19.75','Food','2026-11-28')
  self.s.goal('قراءة','12','2','كتب','2026-12-31')
  self.s.save_salary('5000','2026-11-01','مرتب')
  self.s.post_salary(date(2026,11,28))
  self.s.favorite(2)
 def test_backup_roundtrip_and_salary_history(self):
  self.seed(); raw=self.s.backup(); other=Store(':memory:')
  other.restore(raw)
  self.assertEqual(json.loads(raw)['tables'],json.loads(other.backup())['tables'])
  self.assertEqual(other.post_salary(date(2026,11,28)),0)
  other.db.close()
 def test_restore_rejects_corruption_without_changing_live_data(self):
  self.seed(); original=json.loads(self.s.backup())['tables']
  for mutation in [lambda d:d['tables']['goals'][0].update(target='NaN'),lambda d:d['tables']['favorites'].append({'id':999}),lambda d:d['tables']['tasks'].append(d['tables']['tasks'][0]),lambda d:d['tables']['transactions'][0].update(cents=-2)]:
   obj=json.loads(self.s.backup());mutation(obj)
   with self.assertRaises(ValueError): self.s.restore(json.dumps(obj))
   self.assertEqual(original,json.loads(self.s.backup())['tables'])
 def test_persistence_after_restart(self):
  with tempfile.TemporaryDirectory() as td:
   p=str(Path(td)/'db.sqlite');s=Store(p)
   s.task('حاجة مهمة','2026-11-28','','Normal');s.db.close()
   s=Store(p);self.assertEqual(s.tasks('2026-11-28')[0]['title'],'حاجة مهمة');s.db.close()

if __name__=='__main__': unittest.main(verbosity=2)
