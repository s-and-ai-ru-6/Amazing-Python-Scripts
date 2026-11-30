"""Checks the README's offline FacebookLogin example and fixtures."""
import contextlib
import io
import re
import runpy
import unittest
from pathlib import Path


README = Path("Automate Facebook bot/Readme.md").read_text()
CODE = re.search(r"```python\n(from runpy.*?)\n```", README, re.S).group(1)
EXPECTED = (
    "['navigate:https://www.facebook.com/login.php', "
    "'email:learner@example.test', 'password:example-only', 'click:loginbutton']\n"
)


class FacebookLoginExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demonstrate_login = staticmethod(runpy.run_path(
            "work/R29-T057/example.py"
        )["demonstrate_login"])

    def test_readme_example_executes_and_matches_displayed_output(self):
        # Source anchors: script.py lines 21-29 create the driver and navigate;
        # lines 31-38 fill email/password and click loginbutton.
        namespace = {}
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(CODE, namespace)
        self.assertEqual(output.getvalue(), EXPECTED)

    def test_smallest_string_inputs_use_only_the_offline_driver(self):
        # The smallest fixture is two empty strings accepted by __init__'s
        # public signature; all browser interactions are replaced by FakeDriver.
        actual = self.demonstrate_login("", "")
        self.assertEqual(
            actual,
            ["navigate:https://www.facebook.com/login.php", "email:",
             "password:", "click:loginbutton"],
        )

    def test_ordinary_inputs_show_the_intermediate_and_final_states(self):
        actual = self.demonstrate_login("learner@example.test", "example-only")
        self.assertEqual(
            actual,
            ["navigate:https://www.facebook.com/login.php",
             "email:learner@example.test", "password:example-only",
             "click:loginbutton"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
