import inspect
import unittest
from unittest import mock

from tools.mvs import hybrid_qualification as p
from tools.mvs import hybrid_gameplay as g


class ProducerTests(unittest.TestCase):
    def test_derived_driver_preserves_native_default_and_never_rewrites_strict(self):
        original_native = inspect.getsource(p.q.run_active_scene)
        original_frontend = inspect.getsource(p.q.run_active_scene_frontend)
        native, frontend = p.derived_sources()
        compile(native, '<test native>', 'exec')
        compile(frontend, '<test frontend>', 'exec')
        self.assertIn('hybrid_native_sink.update', native)
        self.assertIn('actual = hybrid_owned_run(', frontend)
        self.assertNotIn('_write_active_scene_contract(', frontend)
        self.assertEqual(original_native, inspect.getsource(p.q.run_active_scene))
        self.assertEqual(original_frontend, inspect.getsource(p.q.run_active_scene_frontend))

    def test_prepare_calibrate_freeze_cli_stages_are_not_human_acceptance(self):
        with mock.patch.object(p, 'prepare', return_value={'stage':'prepared','overall':'pending','human_semantics':'pending'}) as prepare, \
             mock.patch('sys.argv', ['hybrid', 'prepare', '--output', 'local/qualification/new-test']):
            self.assertEqual(0, p.main())
            prepare.assert_called_once()
        with mock.patch.object(p, 'calibrate', return_value={'machine_status':'fail','overall':'fail','human_semantics':'pending'}), \
             mock.patch('sys.argv', ['hybrid', 'calibrate', '--output', 'local/qualification/new-test']):
            self.assertEqual(1, p.main())

    def test_manual_budget_and_actual_config_keys(self):
        self.assertEqual(236, g.budget())
        self.assertLessEqual(g.budget(), 255)
        config = 'input_player1_left = "left"\ninput_player1_right = "right"\ninput_player1_b = "z"\n'
        self.assertEqual('z', g.instructions(config)['fire'])
        self.assertEqual('custom', g.instructions(config.replace('"z"', '"custom"'))['fire'])


if __name__ == '__main__':
    unittest.main()
