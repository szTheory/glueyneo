"""Compiled generic schedule controller; no private schedule or media."""
import ctypes as C
from pathlib import Path
import subprocess
import tempfile
import unittest
from scheduled_snapshot import (require_origin, record_budget_fits, require_ack,
                                callback_record_reserve_fits, certification_budget)
from scheduled_snapshot import conditional_budget


class Capture(C.Structure):
    _fields_ = [('offset', C.c_uint32), ('mask', C.c_uint32)]


class State(C.Structure):
    _fields_ = [(n, C.c_uint32) for n in ('origin', 'next', 'count', 'last')] + [
        ('failed', C.c_bool), ('captures', C.POINTER(Capture))]


class Request(C.Structure):
    _fields_ = [(n, C.c_uint32) for n in
               ('version', 'size', 'mode', 'target', 'mask', 'offset', 'deadline')]


class ScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        out = Path(cls.tmp.name) / 'schedule.dylib'
        subprocess.run(['/usr/bin/cc', '-std=c17', '-Wall', '-Wextra', '-Werror',
                        '-dynamiclib', str(Path(__file__).with_name('scheduled_snapshot.c')),
                        '-o', str(out)], check=True, capture_output=True)
        cls.lib = C.CDLL(str(out))
        cls.fn = C.CFUNCTYPE(C.c_bool, C.POINTER(Request))
        cls.lib.gn_schedule_init.argtypes = [C.POINTER(State), C.POINTER(Capture), C.c_uint32]
        cls.lib.gn_schedule_init.restype = C.c_bool
        cls.lib.gn_schedule_tick.argtypes = [C.POINTER(State), C.c_uint32, C.c_uint32, C.c_bool, cls.fn]
        cls.lib.gn_schedule_tick.restype = C.c_bool
        cls.lib.gn_schedule_edge_valid.argtypes=[C.c_uint32,C.c_uint32,C.c_bool,C.c_bool,C.c_uint32]
        cls.lib.gn_schedule_edge_valid.restype=C.c_bool
        cls.lib.gn_schedule_context_valid.argtypes=[C.c_uint32,C.c_uint32,C.c_bool]
        cls.lib.gn_schedule_context_valid.restype=C.c_bool

    def setUp(self):
        self.state = State()
        self.captures = (Capture * 2)(Capture(3, 0), Capture(6, 1))
        self.assertTrue(self.lib.gn_schedule_init(C.byref(self.state), self.captures, 2))
        self.requests = []
        self.busy = False
        def request(p):
            if self.busy:
                return False
            self.requests.append((p.contents.target, p.contents.deadline))
            return True
        self.callback = self.fn(request)

    def tick(self, seq, mask=0, started=True):
        return self.lib.gn_schedule_tick(C.byref(self.state), seq, mask, started, self.callback)

    def test_origin_requires_started_neutral_and_targets_are_absolute(self):
        self.assertTrue(self.tick(1, 2, False))
        self.assertTrue(self.tick(2, 2))
        self.assertTrue(self.tick(3))
        self.assertEqual(self.state.origin, 3)
        self.assertEqual(self.requests, [(6, 6)])

    def test_busy_retry_cannot_select_later_callback(self):
        self.busy = True
        for n in range(1, 4):
            self.assertTrue(self.tick(n))
        self.assertFalse(self.tick(4))
        self.assertTrue(self.state.failed)

    def test_selected_mask_mismatch_is_sticky_failure(self):
        for n in range(1, 4):
            self.assertTrue(self.tick(n))
        self.assertFalse(self.tick(4, 1))
        self.assertFalse(self.tick(5))

    def test_sequence_gap_rejected(self):
        self.assertTrue(self.tick(1))
        self.assertFalse(self.tick(3))

    def test_plan_boundaries(self):
        for plan in ((0,0),(3601,0),(2,1024)):
            captures=(Capture*1)(Capture(*plan))
            self.assertFalse(self.lib.gn_schedule_init(C.byref(self.state),captures,1))
        self.assertFalse(self.lib.gn_schedule_init(C.byref(self.state),self.captures,7))

    def test_origin_addition_overflow_rejected(self):
        self.state.last=0xfffffffd
        self.assertFalse(self.tick(0xfffffffe))
        self.assertEqual(self.requests,[])

    def test_source_origin_disagreement_not_relabelled(self):
        require_origin(10,10)
        for observed in (9,11):
            with self.assertRaises(ValueError): require_origin(10,observed)

    def test_budget_boundary_preserves_terminal_slot(self):
        self.assertTrue(record_budget_fits(47))
        self.assertFalse(record_budget_fits(48))
        self.assertFalse(record_budget_fits(-1))

    def test_full_ack_tuple_required_before_edge(self):
        require_ack(20,[(2,20,0,0,20)])
        for ack in ((2,20,0,0,21),(3,20,0,0,20),(2,21,0,0,21)):
            with self.assertRaises(ValueError):require_ack(20,[ack])

    def test_three_post_callback_records_reserved(self):
        self.assertTrue(callback_record_reserve_fits(252))
        self.assertFalse(callback_record_reserve_fits(253))
        self.assertFalse(callback_record_reserve_fits(-1))

    def test_certificate_includes_origin_tail_and_terminal(self):
        b=certification_budget(100,[60,70],2,4)
        self.assertEqual(b['total'],4+b['base_burst']+8+3+1+1)
        self.assertTrue(b['additional_capture_delay_unbounded'])
        boundary=255-(b['total']-4)
        self.assertTrue(certification_budget(100,[60,70],2,boundary)['fit'])
        self.assertFalse(certification_budget(100,[60,70],2,boundary+1)['fit'])

    def test_edge_lag_and_burst_context_boundaries(self):
        valid=self.lib.gn_schedule_edge_valid
        self.assertTrue(valid(10,10,False,False,60))
        self.assertTrue(valid(10,42,True,True,49))
        for args in ((10,9,False,False,60),(10,43,False,False,60),
                     (10,42,True,False,49),(10,42,True,True,48)):
            self.assertFalse(valid(*args))

    def test_transition_overlap_is_true_for_every_cadence_phase(self):
        for phase in range(32):
            self.assertTrue(any((phase+age)%2==0 for age in (0,3,7)))
        b=conditional_budget(200,[80,150],[(10,1),(70,0)],20)
        self.assertEqual(b['overlap_events'],1)
        self.assertEqual(b['event_records'],7)
        self.assertEqual(b['additional_capture_delay_records'],0)
        self.assertTrue(b['close_after_last_callback'])

    def test_burst_cannot_release_before_context_age_seven(self):
        check=self.lib.gn_schedule_context_valid
        self.assertTrue(check(17,17,True))
        self.assertFalse(check(17,17,False))
        self.assertFalse(check(16,17,False))
        self.assertTrue(check(18,17,False))
