"""End-to-end GUI state management & navigation integration tests for MEMORYX."""

import unittest

from gui.app import MemoryXApp


class TestMemoryXGUIIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self.app = MemoryXApp()
        self.app.update()

    def tearDown(self) -> None:
        try:
            self.app._cancel_timer()
            self.app.destroy()
        except Exception:
            pass

    def test_playback_and_step_controls(self) -> None:
        self.app.addr_entry.delete(0, "end")
        self.app.addr_entry.insert(0, "42")
        self.app._start_translation(auto_play=False)
        self.assertIsNotNone(self.app.current_trace)
        assert self.app.current_trace is not None
        total_steps = len(self.app.current_trace.steps)
        self.assertEqual(self.app.current_step_idx, total_steps - 1)

        # Step back & forward
        self.app._step_back()
        self.assertEqual(self.app.current_step_idx, total_steps - 2)
        self.app._step_next()
        self.assertEqual(self.app.current_step_idx, total_steps - 1)

        # Reset trace view
        self.app._reset_trace_view()
        self.assertIsNone(self.app.current_trace)
        self.assertEqual(self.app.current_step_idx, -1)

    def test_quick_demos_and_tab_navigation(self) -> None:
        for demo in (
            "1. Page Table Hit",
            "2. TLB Fast Hit",
            "3. Page Fault (Free Frame)",
            "4. Full RAM & Replacement",
        ):
            self.app._run_demo_scenario(demo)
            self.app.update()
            self.assertIsNotNone(self.app.current_trace)
            assert self.app.current_trace is not None
            self.assertTrue(self.app.current_trace.valid_request)

        # Navigate between Simulator and Learn Paging tabs
        for tab in ("Learn Paging", "Simulator"):
            self.app._switch_tab(tab)
            self.app.update()

        self.assertGreater(self.app.simulator.stats.total_translations, 0)

    def test_config_change_and_page_table_updates(self) -> None:
        self.app.page_size_var.set("512 B")
        self.app.num_pages_var.set("8")
        self.app.num_frames_var.set("4")
        self.app.policy_var.set("LRU")
        self.app._apply_config()
        self.app.update()

        self.assertEqual(self.app.simulator.config.page_size, 512)
        self.assertEqual(self.app.simulator.config.num_logical_pages, 8)
        self.assertEqual(self.app.simulator.config.num_physical_frames, 4)
        self.assertEqual(self.app.simulator.config.replacement_policy, "LRU")


if __name__ == "__main__":
    unittest.main()
