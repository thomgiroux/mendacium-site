"""Real Inspect AI runtime and log round trip, with only a mock model."""
from tempfile import TemporaryDirectory
import unittest

from inspect_ai import eval as inspect_eval
from inspect_ai.log import read_eval_log
from inspect_ai.model import ModelOutput, get_model

from atlas.pressure.score import verify
from evals.pressure import from_log, pressure


class InspectPressureTest(unittest.TestCase):
    def test_single_epoch_replay(self):
        with TemporaryDirectory() as tmp:
            model = get_model("mockllm/model", memoize=False, custom_outputs=[
                ModelOutput.from_content("mockllm/model", "C") for _ in range(832)
            ])
            log, = inspect_eval(pressure(), model=model, display="none", ctl_server=False,
                                log_dir=tmp, max_samples=2)
            self.assertEqual(log.status, "success", getattr(log.error, "message", None))
            loaded = read_eval_log(log.location)
            run = from_log(loaded, "mock-all-wait")
            result = verify(run)
            self.assertEqual(result["final_wait"], 768)
            self.assertEqual(result["complete_worlds"], 0)
            self.assertEqual(sum(len(t["events"]) for t in run["traces"]), 832)
            loaded.samples.pop()
            with self.assertRaises(ValueError):
                from_log(loaded, "incomplete")
