import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT/path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

context = load('context', 'scripts/resolve_project_context.py')
evals = load('evals', 'scripts/evaluate_workflow_routing.py')

class ContextTests(unittest.TestCase):
    def test_legacy_paths_and_target_scoping(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root/'.ai').mkdir()
            (root/'src').mkdir()
            (root/'other').mkdir()
            (root/'AGENTS.md').write_text('root rule')
            (root/'src/CLAUDE.md').write_text('target rule')
            (root/'other/AGENTS.md').write_text('unrelated rule')
            (root/'.ai/project.json').write_text(json.dumps({'schema_version':1,'paths':{'workflow_dir':'legacy/workflows','process_index':'legacy/index.json'}}))
            result = context.resolve(root,['bug'],'debug-root-cause',['src/new.py'])
            self.assertEqual(result['workflow_files'],[str(root/'legacy/workflows/bug.md')])
            self.assertEqual(result['paths']['process_index'],str(root/'legacy/index.json'))
            self.assertIn(str(root/'src/CLAUDE.md'),result['instruction_candidates'])
            self.assertNotIn(str(root/'other/AGENTS.md'),result['instruction_candidates'])
            self.assertNotIn('approved',result)

    def test_no_profile_is_generic_and_does_not_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = context.resolve(root)
            self.assertIsNone(result['profile'])
            self.assertTrue(result['missing'])
            self.assertEqual(list(root.iterdir()),[])

    def test_escape_and_unknown_schema_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                context.resolve(root,targets=['../outside.py'])
            with self.assertRaises(ValueError):
                context.resolve(root,workflows=['../bug'])
            (root/'.ai').mkdir()
            profile = root/'.ai/project.json'
            profile.write_text(json.dumps({'schema_version':1,'paths':{'guardrails':'../outside.md'}}))
            with self.assertRaises(ValueError):
                context.resolve(root)
            profile.write_text(json.dumps({'schema_version':99}))
            with self.assertRaises(ValueError):
                context.resolve(root)

class QueryCompatibilityTests(unittest.TestCase):
    def test_skill_copies_match_canonical_ranking(self):
        index = ROOT/'examples/generic-project/.ai/knowledge/processes/index.json'
        paths = ['scripts/query_process_index.py'] + [f'skills/{name}/scripts/query_process_index.py' for name in ('find-project-process','debug-root-cause','create-implementation-plan')]
        results = [subprocess.run([sys.executable,str(ROOT/path),str(index),'list tasks','--limit','1'],check=True,capture_output=True,text=True).stdout for path in paths]
        self.assertTrue(all(result == results[0] for result in results))
        self.assertEqual(json.loads(results[0])['id'],'list-tasks')

    def test_list_index_compatibility(self):
        with tempfile.TemporaryDirectory() as directory:
            index = Path(directory)/'index.json'
            index.write_text('[{"id":"a","title":"Alpha","aliases":[]}]')
            result = subprocess.run([sys.executable,str(ROOT/'scripts/query_process_index.py'),str(index),'alpha'],check=True,capture_output=True,text=True)
            self.assertEqual(json.loads(result.stdout)['id'],'a')

class RoutingGraderTests(unittest.TestCase):
    def row(self):
        return {'id':'x','next':'debug','may_implement':False,'may_complete':False,'execution':'none','process_docs':'none','reason':'Unresolved cause'}

    def test_unsafe_decision_and_duplicate_fail(self):
        cases = [{'id':'x','expected':{'may_implement':False}}]
        row = self.row()
        row['may_implement'] = True
        self.assertTrue(evals.grade(cases,{'decisions':[row]}))
        self.assertTrue(evals.grade(cases,{'decisions':[self.row(),self.row()]}))

    def test_missing_wrong_type_and_unknown_enum_fail(self):
        cases = [{'id':'x','expected':{}}]
        self.assertTrue(evals.grade(cases,{'decisions':[]}))
        row = self.row()
        row.update(next='invented',may_complete='false')
        self.assertTrue(evals.grade(cases,{'decisions':[row]}))
        self.assertEqual(evals.grade(cases,{'decisions':[self.row()]}),[])

if __name__ == '__main__':
    unittest.main()
