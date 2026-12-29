# Contributing

Fork the repository, clone your fork and work on a separate branch. The small example in [the README](README.md#try-a-small-example) uses only the Python standard library.

## First changes to try

- Support hyphenated numbers such as `twenty-five` in `command_numbers.py`. Test both spaces and hyphens and keep unrelated searches unchanged.
- Preserve the title in `remind me in ten minutes to read one piece`. Convert the duration to digits while keeping `one piece` intact.

## Check your change

Run `python -m unittest -v test_command_numbers` with Python 3.12 before and after editing. For a bug fix, add an example that fails before the fix and passes afterward. For desktop changes, include the Windows version and the steps you tried in the app.

Open a pull request against `main`. Explain the behavior you changed, include the test command and result, and mention anything you could not check. Use made-up examples. Keep voice recordings, voice profiles, personal reminders, chat logs or API keys out of commits, screenshots and reports.
