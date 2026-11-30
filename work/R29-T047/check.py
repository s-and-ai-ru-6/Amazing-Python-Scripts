import ast
import unittest
from pathlib import Path
from unittest.mock import Mock
import doctest
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "FlappyBird" / "Flappy.py"


class NeuralNetworkTests(unittest.TestCase):
    def test_model_structure(self):
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        function = next(
            node for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "NeuralNetwork"
        )
        module = ast.Module(body=[function], type_ignores=[])

        # Line 22 passes the input shape to Input.
        # Lines 23–26 set the three fixed hidden layer sizes.
        # Lines 27–28 use output_shape as the final layer size.
        cases = (
            ((1,), 1, [512, 256, 64, 1]),
            ((2,), 2, [512, 256, 64, 2]),
        )

        for input_shape, output_shape, expected_units in cases:
            with self.subTest(input_shape=input_shape, output_shape=output_shape):
                model = Mock()
                model.layers = []
                model.add.side_effect = model.layers.append
                input_layer = Mock(return_value=object())
                dense_layer = Mock(
                    side_effect=lambda units, **options: SimpleNamespace(units=units)
                )
                optimizer = Mock()

                namespace = {
                    "Sequential": Mock(return_value=model),
                    "Input": input_layer,
                    "Dense": dense_layer,
                    "RMSprop": optimizer,
                }
                exec(compile(module, str(SOURCE), "exec"), namespace)
                result = namespace["NeuralNetwork"](input_shape, output_shape)

                input_layer.assert_called_once_with(input_shape)
                self.assertEqual(
                    [call.args[0] for call in dense_layer.call_args_list],
                    expected_units,
                )
                self.assertEqual(
                    [call.kwargs["activation"] for call in dense_layer.call_args_list],
                    ["relu", "relu", "relu", "linear"],
                )
                model.compile.assert_called_once_with(
                    loss="mse", optimizer=optimizer.return_value, metrics=["accuracy"]
                )
                self.assertIs(result, model)
                if output_shape == 2:
                    model.layers.clear()
                    example = doctest.DocTestParser().get_doctest(
                        namespace["NeuralNetwork"].__doc__,
                        namespace,
                        "NeuralNetwork",
                        str(SOURCE),
                        function.lineno,
                    )
                    results = doctest.DocTestRunner().run(example)
                    self.assertEqual(results.attempted, 2)
                    self.assertEqual(results.failed, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)