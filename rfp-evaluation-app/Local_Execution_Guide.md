# Local Execution Guide - Agentic RFP Evaluation

This guide explains how to install and run the Streamlit application on your own computer. Run the commands from the extracted project folder, the folder that contains `app.py`, `requirements.txt`, and `seed_db.py`.

## 1. Prerequisites

- Python 3.10 or newer
- Internet access for the first dependency installation
- A terminal: PowerShell on Windows, or Terminal on macOS/Linux

Check your Python installation:

```text
python --version
```

On some Windows installations, use `py --version` instead. If Python is not installed, install it from [python.org](https://www.python.org/downloads/) and enable the option to add Python to PATH.

## 2. Extract and open the project folder

Extract `Agentic_RFP_Evaluation_Solution.zip`. In your terminal, change directory to the extracted `rfp-evaluation-app` folder. For example, in PowerShell:

```powershell
cd C:\path\to\rfp-evaluation-app
```

Confirm the project files are there:

```powershell
Get-ChildItem
```

You should see `app.py`, `requirements.txt`, `db.py`, `evaluation.py`, `ranking.py`, `seed_db.py`, and the `data` folder.

## 3. Create a virtual environment and install dependencies

A virtual environment keeps this project's Python packages separate from other applications.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, use Command Prompt instead:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

When the environment is active, its name usually appears at the start of the terminal prompt.

## 4. Initialize the local database

Run this once from the project folder after dependencies are installed:

```text
python seed_db.py
```

The app also initializes the database when it starts. By default the SQLite database is stored at `data/rfp_eval.db`. To keep it elsewhere, set `RFP_DB_PATH` before launching the app.

PowerShell example:

```powershell
$env:RFP_DB_PATH = 'C:\data\rfp_eval.db'
```

macOS/Linux example:

```bash
export RFP_DB_PATH="$HOME/rfp_eval.db"
```

## 5. Start the app

From the project folder with the virtual environment active, run:

```text
streamlit run app.py
```

Streamlit will print a local address, usually `http://localhost:8501`. Open that address in your browser. To stop the app, return to the terminal and press **Ctrl+C**.

## 6. Run the included demo without an API key

1. In the app, confirm the active evaluation criteria total 100%.
2. Upload the four PDFs from `data/sample_proposals/`:
   - `Apex_Systems.pdf`
   - `BrightPath_Tech.pdf`
   - `NexaWorks.pdf`
   - `Orbit_Digital.pdf`
3. Set or accept the supplier names, submission dates, and experience ratings.
4. Select **Synthetic demo scores**.
5. Click **Evaluate suppliers**.
6. Review the leaderboard and scorecards, then click **Download complete result as JSON**.

Demo mode uses fixed fictional scores for a repeatable classroom walkthrough. It only accepts the four included supplier names. Use LLM evaluation for other suppliers.

## 7. Configure live LLM evaluations

Live evaluation sends extracted proposal text and the active criteria to the configured OpenAI model. An API key is required and may incur API charges.

### PowerShell for the current terminal session

```powershell
$env:OPENAI_API_KEY = 'paste-your-key-here'
$env:OPENAI_MODEL = 'gpt-4o-mini'
streamlit run app.py
```

### macOS/Linux for the current terminal session

```bash
export OPENAI_API_KEY='paste-your-key-here'
export OPENAI_MODEL='gpt-4o-mini'
streamlit run app.py
```

Then select **LLM evaluation** in the app and upload text-based proposal PDFs. The model name defaults to `gpt-4o-mini`; `OPENAI_MODEL` can override it. Do not commit or share your API key. Environment variables set this way apply only to the terminal session.

## 8. Working with criteria and results

- Active criteria and weights are stored in SQLite. Active weights must total 100% before saving or evaluating.
- Each completed batch receives one `RFP_RUN_ID`; the database stores the run and each supplier's complete result.
- The leaderboard uses deterministic Python formulas and tie-breaks after score validation.
- Use the app's JSON download button to save a portable copy of a completed run.
- The included `data/example_run.json` is a sample export and is not automatically loaded into the app.

## 9. Common issues

| Message or symptom | What to do |
|---|---|
| `streamlit` is not recognized | Activate `.venv`, then run `python -m pip install -r requirements.txt`. Start with `python -m streamlit run app.py` if needed. |
| `ModuleNotFoundError` | Confirm the virtual environment is active and install requirements again. |
| Active weights do not total 100% | Adjust active criterion weights in the Criteria section so their sum is exactly 100%, then save. |
| Missing API key or LLM request fails | Set `OPENAI_API_KEY` in the same terminal session and confirm the key has access to the selected model. Demo mode does not need a key. |
| PDF extraction fails or text is empty | Use a valid, text-based PDF. Image-only scans need OCR before upload. A file extension change does not convert a file into a PDF. |
| Supplier names are duplicated | Give each supplier a unique name within the current run. |
| Demo mode does not recognize a supplier | Demo mode is limited to the four included fictional suppliers. Select LLM evaluation for other names. |
| Browser cannot connect to the local app | Keep the terminal running, use the exact local address printed by Streamlit, and check that port 8501 is available. |

## 10. Reset local data

The database contains your saved criteria and runs. To start with a fresh database, stop the app, back up any results you need, then remove `data/rfp_eval.db`. Run `python seed_db.py` again. This does not remove proposal PDFs or downloaded JSON files.
