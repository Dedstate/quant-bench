import contextlib
import io
import json
import unittest
from unittest.mock import patch
from scripts import preflight


class PreflightTests(unittest.TestCase):
    def test_missing_torch(self):
        with patch.object(preflight, 'package_version', return_value=None):
            self.assertIsNone(preflight.torch_probe()['cuda_available'])

    def test_torch_probe_success(self):
        with patch.object(preflight, 'package_version', return_value='test'), patch.object(preflight, 'command', return_value={'returncode': 0, 'stdout': '{"cuda_available": true}'}):
            self.assertIs(preflight.torch_probe()['cuda_available'], True)

    def test_torch_probe_invalid_output(self):
        with patch.object(preflight, 'package_version', return_value='test'), patch.object(preflight, 'command', return_value={'returncode': 0, 'stdout': 'invalid'}):
            self.assertIsNone(preflight.torch_probe()['cuda_available'])

    def test_exit_codes_and_json(self):
        for state in (True, False, None):
            for required in (True, False):
                with self.subTest(state=state, required=required), patch.object(preflight, 'collect', return_value={'torch_probe': {'cuda_available': state}}), contextlib.redirect_stdout(io.StringIO()) as output:
                    result = preflight.main(['--require-cuda'] if required else [])
                    self.assertEqual(result, 2 if required and state is not True else 0)
                    self.assertIs(json.loads(output.getvalue())['torch_probe']['cuda_available'], state)

    def test_missing_command(self):
        with patch.object(preflight.subprocess, 'run', side_effect=FileNotFoundError):
            self.assertIsNone(preflight.command(['missing'])['returncode'])
