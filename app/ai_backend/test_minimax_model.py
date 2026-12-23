"""Exercise the MiniMax request paths without network or a running Android bridge."""
import asyncio
import os
from pathlib import Path
import runpy
import unittest
from unittest.mock import MagicMock, patch


class TestMiniMaxModel(unittest.TestCase):
    def test_model_and_temperature_in_sync_and_async_requests(self):
        for value, model, temperature in (
            (None, "MiniMax-M2.5", 0.8),
            ("  ", "MiniMax-M2.5", 0.8),
            ("MiniMax-M4", "MiniMax-M4", 1.0),
            ("custom-model", "custom-model", 0.8),
        ):
            with self.subTest(value=value):
                env = {} if value is None else {"MINIMAX_MODEL": value}
                # These subsystems are unrelated to the request; the matrix opens a DB on import.
                isolated = {name: MagicMock() for name in (
                    "genesis_consciousness_matrix", "genesis_ethical_governor",
                    "genesis_evolutionary_conduit",
                )}
                with patch.dict(os.environ, env, clear=True), patch.dict("sys.modules", isolated):
                    module = runpy.run_path(str(Path(__file__).with_name("genesis_connector.py")))
                connector = module["GenesisConnector"]()
                connector.minimax_client = MagicMock()
                create = connector.minimax_client.chat.completions.create
                create.return_value.choices[0].message.content = "reply"
                self.assertEqual(connector._generate_with_minimax_sync("hello", {}), "reply")
                self.assertEqual(asyncio.run(connector._generate_with_minimax("hello", {})), "reply")
                self.assertEqual(len(create.call_args_list), 2)
                for call in create.call_args_list:
                    self.assertEqual(call.kwargs["model"], model)
                    self.assertEqual(call.kwargs["temperature"], temperature)
                    self.assertEqual(call.kwargs["messages"][-1], {"role": "user", "content": "hello"})
