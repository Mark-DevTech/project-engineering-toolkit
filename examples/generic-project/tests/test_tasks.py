import unittest
from src.tasks import Task, list_tasks

class TaskVisibilityTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [Task('one', 'alice', 'Active'), Task('two', 'alice', 'Archived', True), Task('three', 'bob', 'Other user')]

    def test_original_failure_boundary_before_and_after(self):
        # Faithful historical predicate: OR leaked other users' active tasks.
        before = [task for task in self.tasks if task.owner_id == 'alice' or not task.archived]
        self.assertEqual([task.id for task in before], ['one', 'two', 'three'])
        self.assertEqual([task.id for task in list_tasks(self.tasks, 'alice')], ['one'])

    def test_other_user_scope(self):
        self.assertEqual([task.id for task in list_tasks(self.tasks, 'bob')], ['three'])

    def test_empty_and_unknown_user(self):
        self.assertEqual(list_tasks([], 'alice'), [])
        self.assertEqual(list_tasks(self.tasks, 'nobody'), [])

    def test_preserves_order_and_input(self):
        tasks = [Task('b', 'alice', 'Second'), Task('a', 'alice', 'First')]
        self.assertEqual([task.id for task in list_tasks(tasks, 'alice')], ['b', 'a'])
        self.assertEqual(len(tasks), 2)

if __name__ == '__main__':
    unittest.main()
