# Stateless Assistant to AI Agent

Python 3.10+ project using Google Gemini through the OpenAI library. Built with AI assistance.

## Setup and run
Windows: double-click `RUN.bat` and paste your key when asked.

Manual:
```
pip install -r requirements.txt
set the GEMINI_API_KEY environment variable
python run_all.py
```

| Task | Command |
|---|---|
| 1 Baseline | `python assistant.py` |
| 2 Tools and tests | `python -m unittest -v test_tools` |
| 3 Agent | `python agent.py` |
| 4 Memory | `python agent.py "Remember that my project_deadline is ..."`, then ask in a new run |
| 5 Guardrails | `python demo_guards.py` |
| 6 Expense triage | `python scenario_expense.py` |

Output of each step is saved in `evidence/`, run traces in `traces/`.

## Tools (describe_tools output)
```
- read_file(path): Read a text file inside the workspace.
- list_files(folder): List files in a workspace folder.
- word_count(text): Count whitespace-separated words.
- calculator(expression): Evaluate arithmetic safely.
- write_file(path, content): Write a report file.
- remember(key, value): Save a durable fact.
- recall(key): Look up a saved fact.
```

## Task 1: missing capability
The assistant is missing tools: it has no way to open notes.txt. A single call also has no loop, so it cannot act and then check the result.

## Reflection
This project turns a single model call into an agent. The model does not run anything itself. It replies with one JSON object naming a tool and its arguments, and my Python code decides whether to run it. The result goes back into the history as an observation, and the loop repeats until the model answers "final" or the step limit is reached.

Short-term memory is the message history of one run. Long-term memory is memory.json, written by the remember tool and read by the recall tool, so a new process can still use it. Every run is also saved as a JSON trace, which shows each thought, action, argument and observation.

Safety is handled in code, not by trusting the model. The calculator walks the syntax tree and allows only numbers and arithmetic operators, with a limit on large powers. File tools stay inside the project folder. Writing requires my approval. Model calls are retried with growing delays, tool arguments are checked before use, and a step limit stops endless loops.

I changed two weak points in the starter code. Comparing path text with startswith can accept a sibling folder with a similar name, so I used is_relative_to. The thread pool timeout still waits for the slow tool when the with block closes, so I used a daemon thread.

Limitations: a timed out thread is abandoned rather than killed, the model can still make mistakes in its plan, and the step limit and retry evidence in demo_guards.py use a scripted model so that the failures are repeatable.

## Comparison of Task 1 and Task 3, and a failure case
Same question, without tools (Task 1):

> I cannot check the file `notes.txt` because I do not have access to your computer, local files, or any external tools. 

To find out how many words are in it, you can:

* **Paste the contents here**, and I will count the words for you.
* **If you are on Mac/Linux/Git Bash**, open a terminal in that folder and run:
  ```bash
  wc -w notes.txt
  ```
* **If you are on Windows (PowerShell)**, run:
  ```powershell
  (Get-Content notes.txt | Measure-Object -Word).Words
  ```
* **Open it in a text editor** like Microsoft Word, Google Docs, or VS Code, which usually displays the word count in the status bar.

With the agent loop (Task 3):

> There are 10 words in the file notes.txt.

The first is a single call that cannot open the file. The second can call tools, read the result and then answer.

Failure and fix: in the first live expense triage run the agent gave a final answer with the totals but never called write_file, so report.md was not created. The loop now rejects a final answer until the required file exists. I also found that a thread pool timeout still waits for a slow tool, so guards.py uses a daemon thread.
