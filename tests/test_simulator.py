"""Comprehensive unit tests for the MEMORYX paging & address translation engine."""

import unittest

from core import MMUSimulator, MemoryConfig, parse_logical_address


class TestAddressParsing(unittest.TestCase):
    def test_decimal_and_hex_parsing(self):
        self.assertEqual(parse_logical_address("0"), 0)
        self.assertEqual(parse_logical_address("540"), 540)
        self.assertEqual(parse_logical_address("0x21C"), 540)
        self.assertEqual(parse_logical_address("  0X1a4 "), 420)

    def test_invalid_inputs(self):
        for bad in ["", "   ", "-5", "abc", "0xZZ", "12.5"]:
            with self.assertRaises(ValueError):
                parse_logical_address(bad)


class TestMemoryConfig(unittest.TestCase):
    def test_bit_calculations(self):
        cfg = MemoryConfig(page_size=256, num_logical_pages=16, num_physical_frames=8)
        cfg.validate()
        self.assertEqual(cfg.offset_bits, 8)
        self.assertEqual(cfg.page_bits, 4)
        self.assertEqual(cfg.logical_address_bits, 12)
        self.assertEqual(cfg.max_logical_address, 4095)

        cfg_4k = MemoryConfig(page_size=4096, num_logical_pages=32, num_physical_frames=16)
        cfg_4k.validate()
        self.assertEqual(cfg_4k.offset_bits, 12)
        self.assertEqual(cfg_4k.page_bits, 5)
        self.assertEqual(cfg_4k.max_logical_address, 32 * 4096 - 1)

    def test_invalid_config(self):
        with self.assertRaises(ValueError):
            MemoryConfig(page_size=300).validate()
        with self.assertRaises(ValueError):
            MemoryConfig(num_logical_pages=10).validate()
        with self.assertRaises(ValueError):
            MemoryConfig(replacement_policy="RANDOM").validate()


class TestAddressTranslation(unittest.TestCase):
    def setUp(self):
        self.cfg = MemoryConfig(
            page_size=256,
            num_logical_pages=8,
            num_physical_frames=4,
            tlb_enabled=True,
            tlb_size=2,
            replacement_policy="FIFO",
        )
        self.sim = MMUSimulator(self.cfg)
        self.sim.clear_all_mappings()

    def test_direct_translation_math(self):
        # Map Page 2 -> Frame 3
        self.sim.set_page_mapping(2, 3)
        # Logical address = 2 * 256 + 42 = 554
        trace = self.sim.translate("554")
        self.assertTrue(trace.valid_request)
        self.assertIsNotNone(trace.record)
        assert trace.record is not None
        self.assertEqual(trace.record.page_number, 2)
        self.assertEqual(trace.record.offset, 42)
        self.assertEqual(trace.record.frame_number, 3)
        # Physical = 3 * 256 + 42 = 810
        self.assertEqual(trace.record.physical_address, 810)
        self.assertFalse(trace.record.page_fault)
        self.assertFalse(trace.record.tlb_hit)  # First access is TLB miss

        # Second access to Page 2 (different offset 100 -> 612) should be a TLB HIT!
        trace2 = self.sim.translate("0x264")  # 612
        self.assertTrue(trace2.valid_request)
        assert trace2.record is not None
        self.assertEqual(trace2.record.page_number, 2)
        self.assertEqual(trace2.record.offset, 100)
        self.assertEqual(trace2.record.frame_number, 3)
        self.assertEqual(trace2.record.physical_address, 3 * 256 + 100)
        self.assertTrue(trace2.record.tlb_hit)
        self.assertFalse(trace2.record.page_fault)

    def test_different_page_sizes(self):
        for page_size in [64, 512, 1024, 4096]:
            sim = MMUSimulator(MemoryConfig(page_size=page_size, num_logical_pages=8, num_physical_frames=4))
            sim.clear_all_mappings()
            sim.set_page_mapping(5, 2)
            offset = page_size - 7
            logical = 5 * page_size + offset
            trace = sim.translate(logical)
            self.assertTrue(trace.valid_request)
            assert trace.record is not None
            self.assertEqual(trace.record.page_number, 5)
            self.assertEqual(trace.record.offset, offset)
            self.assertEqual(trace.record.physical_address, 2 * page_size + offset)

    def test_page_fault_with_free_frame(self):
        # No pages mapped initially -> accessing page 1 causes page fault and loads into frame 0
        trace = self.sim.translate(1 * 256 + 15)
        self.assertTrue(trace.valid_request)
        assert trace.record is not None
        self.assertTrue(trace.record.page_fault)
        self.assertIsNone(trace.record.evicted_page)
        self.assertEqual(trace.record.frame_number, 0)
        self.assertEqual(trace.record.physical_address, 15)
        self.assertTrue(self.sim.page_table[1].valid)

    def test_fifo_replacement_when_ram_full(self):
        # Fill all 4 frames: Pages 0, 1, 2, 3 in order
        for p in range(4):
            self.sim.translate(p * 256 + 1)
        # Access Page 0 again (does NOT change FIFO load order)
        self.sim.translate(0 * 256 + 5)

        # Now access Page 4 -> RAM is full, FIFO must evict Page 0 (loaded earliest)
        trace = self.sim.translate(4 * 256 + 20)
        assert trace.record is not None
        self.assertTrue(trace.record.page_fault)
        self.assertEqual(trace.record.evicted_page, 0)
        self.assertFalse(self.sim.page_table[0].valid)
        self.assertTrue(self.sim.page_table[4].valid)
        # Ensure evicted page 0 is also removed from TLB
        self.assertFalse(any(e.page_number == 0 for e in self.sim.tlb))

    def test_lru_replacement_when_ram_full(self):
        self.sim.reconfigure(
            MemoryConfig(
                page_size=256,
                num_logical_pages=8,
                num_physical_frames=4,
                tlb_enabled=True,
                tlb_size=2,
                replacement_policy="LRU",
            ),
            load_defaults=False,
        )
        # Load pages 0, 1, 2, 3
        for p in range(4):
            self.sim.translate(p * 256 + 1)
        # Touch Page 0 so Page 1 becomes the Least Recently Used
        self.sim.translate(0 * 256 + 10)

        # Access Page 4 -> LRU must evict Page 1
        trace = self.sim.translate(4 * 256 + 50)
        assert trace.record is not None
        self.assertTrue(trace.record.page_fault)
        self.assertEqual(trace.record.evicted_page, 1)
        self.assertFalse(self.sim.page_table[1].valid)
        self.assertTrue(self.sim.page_table[0].valid)
        self.assertTrue(self.sim.page_table[4].valid)

    def test_out_of_range_and_invalid_addresses(self):
        # Max logical address = 8 * 256 - 1 = 2047
        trace_oob = self.sim.translate("2048")
        self.assertFalse(trace_oob.valid_request)
        self.assertIn("out of bounds", trace_oob.error_message.lower())

        trace_bad = self.sim.translate("not_a_number")
        self.assertFalse(trace_bad.valid_request)
        self.assertEqual(self.sim.stats.invalid_requests, 2)
        self.assertEqual(self.sim.stats.successful_translations, 0)

    def test_statistics_tracking(self):
        self.sim.set_page_mapping(0, 2)
        self.sim.translate("10")   # Page 0: TLB miss, PT hit
        self.sim.translate("20")   # Page 0: TLB hit
        self.sim.translate("300")  # Page 1: TLB miss, Page Fault
        self.assertEqual(self.sim.stats.total_translations, 3)
        self.assertEqual(self.sim.stats.successful_translations, 3)
        self.assertEqual(self.sim.stats.tlb_hits, 1)
        self.assertEqual(self.sim.stats.tlb_misses, 2)
        self.assertEqual(self.sim.stats.total_page_faults, 1)
        self.assertAlmostEqual(self.sim.stats.page_hit_rate, (2 / 3) * 100, places=2)

    def test_step_snapshots_always_synchronized(self):
        # Fill all 4 frames, then trigger a fault + eviction and verify every step's snapshots
        for p in range(4):
            self.sim.translate(p * 256 + 1)
        trace = self.sim.translate(4 * 256 + 33)
        self.assertTrue(trace.valid_request)

        for step in trace.steps:
            assert step.frames_snapshot is not None
            assert step.page_table_snapshot is not None
            assert step.tlb_snapshot is not None
            assert step.queue_snapshot is not None

            # 1. Page Table valid entries <-> RAM frames must agree 1-to-1
            valid_pt = {
                p: e.frame_number
                for p, e in step.page_table_snapshot.items()
                if e.valid
            }
            ram_map = {
                p: f_idx
                for f_idx, p in enumerate(step.frames_snapshot)
                if p is not None
            }
            self.assertEqual(valid_pt, ram_map)

            # 2. Every TLB entry must match a valid Page Table & RAM frame
            for tlb_e in step.tlb_snapshot:
                self.assertIn(tlb_e.page_number, valid_pt)
                self.assertEqual(tlb_e.frame_number, valid_pt[tlb_e.page_number])

            # 3. Replacement queue must contain the exact set of pages in RAM
            self.assertEqual(set(step.queue_snapshot), set(ram_map.keys()))


if __name__ == "__main__":
    unittest.main()
