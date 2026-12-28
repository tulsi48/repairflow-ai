# Repair dispatch | Shramii internship exercise

A text simulation with fictitious customers. No phone numbers, outbound calls or real bookings. Start with the offline test model, then try live language extraction. See Integration.pdf for the proposed platform design.

![Agent routing](flow.png)

## Windows PowerShell, Python 3.11 or 3.12

Extract the archive, open the repair folder in VS Code and run from that folder. Use a fresh terminal with LIVE unset for deterministic tests.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
python demo.py
python demo.py --ask
```

If activation is blocked, use .\.venv\Scripts\python.exe instead of python. The batch writes results.json with conversations, parsed details, decisions and all eight cases. The interactive command previews one customer against empty capacity, without changing the batch. Try key 1, then “Fridge leaking, near Park, 09” and “What is the inspection fee?” or “पंखा खराब, पास मंदिर, 09”. Submit a blank key to simulate no answer.

## What runs

- demo.py supplies ten original visits and four standby requests. Tomorrow uses India time. Each graph invocation gets the occupied slots from earlier decisions. Original requests get priority, then FIFO standby. The daily target is ten. Slots start at 09, 11, 14 and 16, one job per technician per slot. All three technicians are interchangeable. First available wins, so workload can be uneven. Unverified requests are released for this mock dispatch and require a fresh capacity check on review.
- agent.py routes on the key, validates details and applies explicit rules. A human handoff is a queued record, not an automatic resolution. The urgent flag lets reviewers sort hazards first. Stop ends the call. There is no real dialer or cross-day suppression service.
- Offline extraction uses a comma-separated pattern and a LangChain FakeListChatModel with a Pydantic parser. It does not demonstrate arbitrary language understanding. For free-form Hindi or English, set the following in PowerShell with your own model account. Live requests may cost money. Use mock data only.

```powershell
$env:OPENAI_API_KEY = Read-Host "OpenAI key" -MaskInput
$env:LIVE = "1"
python demo.py --ask
Remove-Item Env:LIVE
```

Use PowerShell 7 for -MaskInput or set secrets in your IDE environment. Live mode uses ChatOpenAI with structured output. The FAQ is small enough for keyword retrieval. One matching passage goes into the answer prompt. Only a verbatim return is accepted. Unsupported questions go to review. The offline model echoes the selected passage. Keyword matching can miss paraphrases or partially match compound questions. An inspection fee of ₹299 and basic cleaning at ₹499 are mock prices. No final repair price is known.

## Database demo

Start Docker Desktop, then run the following in the project folder. Wait for both services to be ready before running the batch.

```powershell
docker compose up -d
docker compose ps
python demo.py --db
docker compose exec -T postgres psql -U demo -d demo -c "\dt repair.*"
Get-Content tomorrow.sql | docker compose exec -T postgres psql -U demo -d demo
docker compose exec mongo mongosh repair --eval 'db.calls.find({action:"human",group:"batch"}).sort({"details.flag":-1})'
```

Run --db once per day on a fresh demo database. Repeating a committed batch raises a unique constraint error. For disposable local data only, docker compose down -v removes the demo volumes before a fresh start. Existing services can use PG_DSN and MONGO_URI instead. Never point this demo at a production database.

PostgreSQL enforces relationships between customers, visits, technicians, standby order, responses and schedule. See schema.sql. The composite primary key prevents double booking even if two processes race. A second unique constraint prevents one customer receiving two visits that day. MongoDB stores variable transcripts, nested details and decisions together. See document.json for a real saved mock record. Query human cases with db.calls.find({action:"human",group:"batch"}). The eight test records live in a separate MongoDB group. Database writes happen after the batch. A failure between SQL commit and MongoDB write requires reconciliation. The outbox in Integration.pdf is a proposed production improvement.

## LangSmith evidence

Use your own LangSmith account and PowerShell 7. No model key is needed for offline traces. Keep secrets out of Git.

```powershell
$env:LANGSMITH_TRACING = "true"
$env:LANGSMITH_API_KEY = Read-Host "LangSmith key" -MaskInput
$env:LANGSMITH_PROJECT = "shramii-repair"
$env:LANGCHAIN_CALLBACKS_BACKGROUND = "false"
python demo.py
python demo.py --failure
```

In the project open Tomorrow repair batch for success and the red Repair 01 run for failure. The second command intentionally raises a simulated detail service outage and exits with an error. This demonstrates a failed execution. A normal human handoff is a successful business outcome. Inspect the mock inputs, share those two traces and include their links with your submission. If sharing is disabled, use an account or workspace that permits reviewer access.

## Results and review

| Test | Observed outcome |
|---|---|
| 7 | Invalid key recorded, review |
| Silence | No answer recorded, review |
| Confirm then unavailable | Contradiction blocks dispatch |
| Maybe after lunch | Request exact time |
| Full 09 slot | Ask for alternative |
| Burning smell | Urgent human review |
| Repair cost | Admit unknown and request quote |
| Do not call | Stop and suppress |

The sample run produced seven reservations, six human cases and one cancellation. The four standby customers are included in the seven. training.jsonl contains ten input/output pairs, with nulls for missing fields. No training is required.

For the review, walk through Mock 1 and Mock 4 side by side. Explain why the same requested hour succeeds for one and fails for the other. Show the database constraint, Mock 9 in MongoDB, and why the model cannot authorize a booking or invent a repair quote. Run the tests before recording. Replace the captioned walkthrough with your own narration if possible.
