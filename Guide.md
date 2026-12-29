# JARVIS for Windows x64

Double-click JARVIS.exe in the dist folder. Keep the JARVIS Runtime folder beside it. To move JARVIS, copy both together. This unsigned build uses Windows .NET Framework and Microsoft Edge WebView2. Python and the English speech model are bundled. Exit other copies of JARVIS first to avoid duplicate listeners and shortcut conflicts.

## Command Center

- The overview, intelligence feed and executive briefing use local tasks, calendar entries, reminders and live system readings. The network indicator reports Windows connectivity. A saved key does not verify provider availability or remaining credit.
- AI Core includes live performance graphs, GPU temperature when available, usage, weather, Files, Voice ID and Activity. Settings is in the top-right gear menu.
- Agents shows the six workers, assignment form, schedules and results.
- Tasks supports adding, editing, completing and deleting local tasks. Calendar shows local meetings, dated tasks and reminders. The mission timeline shows up to four scheduled entries for today. There is no external calendar or email sync.
- Memory manages saved preferences. Conversations includes the command box, document summaries, replies and Activity. Use Ctrl+K to search. Knowledge Base filters saved memories and recent conversations locally.
- Tools & Skills lists available actions. Workflows contains six presets. Deep Work starts a 25-minute timer and opens unfinished tasks. Use Focus Mode to check or stop the timer.
- Memory Insights plots local activity over 14 days from up to 500 messages, 500 memories and 250 actions. LLM Status shows the supported providers and current configuration.
- Choose Set up voice to enroll, or Talk to Jarvis to listen after enrollment. The account menu includes Voice ID, text commands, settings, minimize and exit.

## Background assignments

Open Agents and choose a worker. Fill in the assignment, optionally choose a start time and repeat interval, then select Run now or Schedule. You can leave the dashboard or close it to the system tray. Check Job history for progress, results, and the last ten runs of each assignment. Select a result to view or export it as a plain text file with approval. Windows notifications use your existing notification settings.

- Coding sends a specification or code to the selected model and saves its answer. Fenced Python blocks are syntax checked. Generated programs never run automatically.
- Research searches Google News for the topic and uses the selected model to produce a cited digest of up to eight headlines. It does not read the full articles.
- Memory searches locally and groups repeated saved facts, ignoring capitalization and punctuation. Leave the field blank to review all facts. Original memories stay unchanged.
- Browser takes a read-only snapshot of a public HTTPS page. The first run establishes a baseline. A repeating assignment compares subsequent snapshots against the previous run. Use a direct URL without parameters or login. It reads static text up to 20,000 characters and cannot click, sign in, or submit forms.
- Task turns a goal into up to six local checklist items with the selected model. Blank assignments generate local deadline reports. Only reports can repeat. Cancelling or deleting an old job does not remove tasks it already created.
- System samples CPU, memory and disk utilization over five seconds and includes available GPU readings. Set a threshold to flag resource use in the report and tray notification.

In Conversations, try “system agent 85”, “research agent space technology”, “memory agent hiking” or “task agent plan a weekend picnic”. These one-time assignments also work by voice after Voice ID enrollment. Type exact URLs for Browser. Jobs do not receive your chat history, API keys in prompts, or unrestricted computer control.

Each agent processes one job at a time and different agents can run concurrently. Hourly, daily and weekly intervals count from the end of a successful run. A failed job stops repeating until you schedule it again. Run again makes a one-time copy. Cancelling an active request can take until the current operation returns. Provider fees may still apply. A full exit or PC sleep pauses work. Queued jobs resume after launch and interrupted jobs need manual review. Enable startup in Settings for work after sign-in.

The same monthly spending estimate applies to paid agents and chat. Review provider prices before scheduling. The local SQLite database stores job prompts, snapshots and results separately from chat. Deleting chat or memories does not remove job reports. Use Delete in job history for those. Avoid putting secrets in assignments.

## First run

1. Choose Set up voice or Talk to Jarvis for Voice ID. You can use text commands without enrollment. In Settings choose OpenAI or Groq and enter a fresh key for that provider. Never paste credentials in chat. Use **Test AI connection**. The test makes a small paid request. A key is optional for local commands.
2. Choose the microphone, press **Test recognition** and speak a short phrase. Check the recognized words. Raise sensitivity for quieter speech. Use Preview to check your speakers. Ryan is a British neural voice, not a clone. The online voices send reply text to Microsoft and fall back to Windows speech on failure. Choose Windows or Silent for local output.
3. Enable local wake listening if desired. Set your weather city, name and startup preference. Choose **Save & finish**. A warning appears if Windows cannot persist your key.
4. Press **Ctrl + Alt + J** to interrupt playback and listen. Recognition pauses during playback to avoid feedback. With wake enabled, say “Jarvis” and wait for the short tone before giving a command. The listening window lasts 12 seconds. Silent mode skips the tone. For a single phrase, say “Jarvis, show yourself”, “Jarvis, go to sleep” or “Jarvis, wake up”. Standby still monitors for wake commands. Use Mute for privacy. Listen and the shortcut reactivate the mic. The ten-second follow-up window may pick up nearby speech.
5. Close the dashboard to leave reminders and wake listening running. Double-click the tray icon to restore. Right-click it for Exit JARVIS. Timers do not wake a powered-off or sleeping PC. Overdue reminders run at next startup.

## Try it

- Locally try “open Notepad”, “open Discord and Spotify”, “set volume to thirty percent”, “search YouTube for hunting videos”, “timer 30 seconds”, “diagnostics”, “weather today”, “remember that my favorite game is Fortnite” or “close everything you opened”.
- With an AI key try “What did we talk about yesterday?”, “Find today's space news and summarize it”, or “Create a checklist in packing.txt and remind me at 7 PM to review it”. Use a model supporting streaming and function calls. Screen summaries also require image support. The default Groq model is for text.
- Use Document to select text, Markdown, DOCX or a PDF with selectable text. Only the first 14,000 characters are sent after approval. Screenshot summaries send the primary monitor after approval and a three-second delay. Check for private information first.
- Activity shows actual tool results. Launchers, media keys and web searches can acknowledge a request without verifying the final outcome. Games require installed launchers, registered links and signed-in accounts. Close tracking covers matching new windows from this session. Temperature monitoring uses NVIDIA's nvidia-smi when available.

## Privacy and spending

Windows Credential Manager stores keys under Desktop.JARVIS.OpenAI and Desktop.JARVIS.Groq. Settings can remove them. Local history, preferences, reminders, estimates and event times use SQLite under %LOCALAPPDATA%\JarvisDesktop. Its database is unencrypted. Clear chat and activity in Settings. Edit or delete saved facts under Memory. Recent chat and approved memories accompany provider requests. Weather uses Open-Meteo and news uses Google News. Spoken commands are recognized locally with Vosk. Online replies and tool results may contain personal data.

The local monthly estimate uses one configurable USD rate per million tokens across requests. Set a conservative rate for each model and check your provider dashboard. It reserves estimated headroom before calls, including vision. Missing usage or interrupted calls can produce conservative estimates. It cannot enforce an account-wide billing cap. Set the saved limit to zero to block AI requests.

File actions are confined to JARVIS Files. New text and Markdown files, moving files, recycling files, memory additions, and window close requests require confirmation. Review every prompt. There is no arbitrary shell execution, payment, message sending or shutdown tool. Voice matching does not replace Windows sign-in.

## Rebuild

From the source folder, use 64-bit Python 3.12 in a fresh environment. Run python -m pip install -r requirements.txt then run .\build.ps1 in PowerShell. Native.dll is built from Native.cs with the .NET Framework C# compiler /target:library. The build downloads the Vosk small US English 0.15 model from https://alphacephei.com/vosk/models/ when absent. See README.md for the build layout.


## Personal voice calibration

Click Voice ID, then Start calibration. In a quiet room, read each of three lines at your usual speaking distance, waiting for the text to change before continuing. A separate final phrase checks your match before the app saves anything. Start again if the 90-second timer expires. If you need a different mic, use Later and choose it in Settings. The app checks speech locally with Vosk and 3D-Speaker CAM++ through sherpa-onnx. No calibration recordings are written to disk. Windows DPAPI protects the reference vectors in %LOCALAPPDATA%\JarvisDesktop\voice-profile.dpapi. Use Voice ID to test, replace or delete this file. Voice commands are locked while it is absent.

After setup, try “Jarvis, show me my system diagnostics” as one sentence. Alternatively, say “Jarvis”, wait for the tone and give the command. Both the wake-only phrase and the following command must match. Short or overlapping speech can be rejected. Anyone with access to your unlocked desktop can change the enrollment. A similar voice or a replay may fool the matcher. Keep confirmation prompts enabled. Only approved voice commands should reach the normal command handler. Recognized commands may be sent to the configured AI service. The dedicated Test my voice button never dispatches commands.

For rebuilding, download 3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx from the k2-fsa/sherpa-onnx GitHub release speaker-recongition-models into work\speaker.onnx. SHA256 98DAF9BCF1C8ABF3DB374FEC4C27A5EDA7C58705BB3F180D057B085A72A88BB5.




 
## Automatic teams
Speak or type a goal in Conversations, or use Agents → Auto. For example, “Check my PC performance and write a Python script to monitor disk space.” Say “in the background” for an ambiguous goal. JARVIS plans one job, runs independent checks concurrently, then passes reports to Coding or Task as needed. Open Agents → Job history → Results for the combined answer and source reports. Click Cancel or say “cancel job 3” using your job ID. Cancellation cannot undo saved tasks or requests already sent. Closing to the tray keeps jobs running. After exiting, review interrupted jobs before retrying.

Team requests use your configured AI provider for planning and synthesis. The goal and selected findings (potentially including saved memories, planner content, page excerpts and device readings) can be sent to that provider. Research submits a topic to Google News. Each team can use several paid calls. Use public pages without credentials. Generated code is never run. To save tasks explicitly ask to create tasks in your planner. Automatic teams are one-time jobs. Choose an individual worker for recurring checks.


## Launch games
Say “Jarvis, list my games” to rescan installed Steam and Epic games and known Minecraft and Roblox entries. Say “Jarvis, play Fortnite”, “Jarvis, open Call of the Wild”, “Jarvis, play Farming Simulator” or “Jarvis, start Minecraft”. Minecraft starts the Windows edition. Ask for Minecraft Launcher for Java. Steam or Epic might require a sign-in, update, or game selection. JARVIS checks for the game window for eight seconds, so slower launches can still finish after an unverified response.
