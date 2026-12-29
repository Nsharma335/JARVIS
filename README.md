# JARVIS for Windows

A desktop assistant for managing reminders, tasks and local workflows by voice or keyboard. The command center combines a daily briefing, calendar, focus timer and system readings. Try typing "list my games" or use the Tasks panel to add a reminder.

## Try a small example

Try the command parser without a microphone, a Windows build or an API key. Use Python 3.12 from the repository root.

~~~sh
python -c "from command_numbers import numeric_command; print(numeric_command('timer for twenty five minutes'))"
python -m unittest -v test_command_numbers
~~~

The timer command should print `timer for 25 minutes`.

## Help improve JARVIS

[Browse open beginner issues](https://github.com/Starzi2/JARVIS/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) or [see all help wanted](https://github.com/Starzi2/JARVIS/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22).

You can work on the Python parser from any OS using the example above. The project also needs help with keyboard navigation, Windows setup and documentation. Pick an open issue, check the comments for work in progress, and share your approach before starting. The [contributor guide](CONTRIBUTING.md) explains how to test and submit a change.

## Build on Windows x64

Use Python 3.12 x64, .NET Framework 4.x with its C# compiler, and Microsoft Edge WebView2. From the repository root in PowerShell run

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force work
~~~

Download **3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx** from the [sherpa-onnx speaker model release](https://github.com/k2-fsa/sherpa-onnx/releases/tag/speaker-recongition-models) and save it as **work/speaker.onnx**. The script checks its SHA-256, compiles the Windows bridge, downloads the Vosk English recognition model and packages the application.

~~~powershell
.\build.ps1 -python "$PWD\.venv\Scripts\python.exe"
.\dist\JARVIS\JARVIS.exe
~~~

Keep the executable next to its JARVIS Runtime directory. See the [user guide](Guide.md) for voice enrollment, provider settings, keyboard shortcuts and troubleshooting.

## Data and connectivity

Speech recognition runs locally. Voice matching can make mistakes and is not a security boundary. The local SQLite database is unencrypted. Keep personal data, voice profiles and credentials out of the repository. Optional online features can send prompts, document excerpts, saved context or device information to external services and may incur provider charges. Review the guide before enabling them.

## Licensing

The project source is available under the [MIT License](LICENSE). Third-party software and models retain their own terms.
