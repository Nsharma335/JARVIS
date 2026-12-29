# Contributing

Fork the repository, clone your fork and work on a separate branch. The small example in [the README](README.md#try-a-small-example) uses only the Python standard library.

## Find an open task

| Interest | Starting points |
| --- | --- |
| Python and tests | [Hyphenated numbers](https://github.com/Starzi2/JARVIS/issues/1) or [reminder titles](https://github.com/Starzi2/JARVIS/issues/2) |
| Writing and usability | [Keyboard-only setup](https://github.com/Starzi2/JARVIS/issues/3) |
| HTML and accessibility | [Search labels](https://github.com/Starzi2/JARVIS/issues/4) or [reduced motion](https://github.com/Starzi2/JARVIS/issues/5) |
| PowerShell | [Speaker model diagnostics](https://github.com/Starzi2/JARVIS/issues/6) |

Check the [current issue list](https://github.com/Starzi2/JARVIS/issues) for availability. Leave a comment on an open task before starting. If a change touches the same code as another open pull request, coordinate with its author to avoid duplicate work.

## Check your change

Run `python -m unittest -v test_command_numbers` with Python 3.12 before and after editing. For a bug fix, add an example that fails before the fix and passes afterward. For desktop changes, include the Windows version and the steps you tried in the app.

Open a pull request against `main`. Explain the behavior you changed, include the test command and result, and mention anything you could not check. Use made-up examples. Keep voice recordings, voice profiles, personal reminders, chat logs or API keys out of commits, screenshots and reports.
