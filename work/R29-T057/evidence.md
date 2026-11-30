# R29-T057 check evidence

- Command: `python3 work/R29-T057/check.py`
- Runtime: Python 3.9.6
- Result: 3 tests passed.
- Smallest fixture: empty email/password strings; expected trace is login URL navigation, empty email/password form inputs, and a login-button click.
- Ordinary fixture: `learner@example.test` / `example-only`; expected trace is displayed verbatim in the README and asserted by executing its code block.
- External effects: WebDriver, waits, and group IDs are replaced/disabled; no browser, network, credential, or group post is used.
