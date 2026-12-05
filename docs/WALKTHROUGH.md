# A beginner's modification lab

Use a private local copy and fictional data throughout. First run the Windows steps in README.md. Your first milestone is to see 127 on the unmodified optimiser page. Keep the server terminal open and use a second terminal for the experiments.

### 1. Trace a single recommendation

Search “airflow and cooling”, first with keyword and then semantic retrieval. Expand a role. Open data/jobs.json and search for its CL identifier. Identify its mandatory requirements, preferred requirements and employer location. In app/ranking.py find the expression for overlap. For a job requiring CFD and Python, with Numerical methods preferred, a candidate with Python only has overlap 1 / 2.5 = 0.4. Multiply each displayed component by its configured weight and sum. The card scales this unit-interval result to 100.

### 2. Recreate a counterfactual by hand

Use the default profile. In What-if simulator, clear any suggested skills, leave both filters unrestricted, add SQL and compare. Find a Data Engineering Intern that needs Python and SQL. The candidate now satisfies both. Inspect a Predictive Maintenance Intern: adding SQL cannot supply Machine learning or Pandas. Any movement for an unchanged role can come from competitors changing rank.

### 3. Change a model assumption

Copy data/skills.json before editing it. Raise the estimated cost of Statistics above ₹1,000. Restart the server so the new catalogue is loaded, then run the default optimisation again. Explain which constraint rules out the old plan. Restore the file and restart to reproduce the bundled results. A re-run with modified assumptions is a new experiment. Keep its inputs with any numbers you report.

### 4. Import an opportunity

Copy one object from data/jobs.json into a new file changes.json wrapped in square brackets. Give it ID CL-950, company “Workshop Fixture” and expiry 2027-06-30. Import it using the README command. Search the index, then change only salary and import it again. The ingestion output should say embedded=False on the salary edit. Change the description and repeat. Set expiry to 2026-12-05 to remove it from the default active market. Use a separate database path for this lab if you want the original 114 active rows for a demo.

### 5. Inspect the SQL directly

From the project root run `python -m sqlite3 careerlens.sqlite3` using Python 3.12. Execute:

```sql
SELECT id, expires FROM jobs WHERE expires > '2026-12-05' ORDER BY id LIMIT 5;
SELECT skill, count(*) AS demand FROM requirements r
JOIN jobs j ON j.id = r.job
WHERE r.mandatory = 1 AND j.expires > '2026-12-05'
GROUP BY skill ORDER BY demand DESC;
```

The first query reads current identities. The second counts mandatory demand among active roles. Counts alone cannot tell you which combination is feasible or optimal. Use `.quit` to leave the shell.

### 6. Follow a tool call

Ask the offline agent for remote internships and then a salary refinement. Inspect the tool arguments. The second operation supplies only new constraints. app/agent.py merges them with the stored filter state. A “compare the first two” command uses the previous search's IDs. Make the same request in a fresh private browser session before searching. The agent asks for enough IDs. Switch to the local model only after installing and starting Ollama, and compare the actual tool requests.

### 7. Add your own relevance judgment

Pick a realistic query before reading its ranked results. Read the 12 seed role families and decide which should count as relevant. Append the query and these 1-based family indices to evaluation/queries.json. Run `python -m evaluation.run`. Explain separately how precision, recall and latency changed. A stronger future benchmark uses independently judged unique postings and queries from people who did not design the vocabulary.

### 8. Defend a failure

Start from the included keyword failure on “investigate airflow around a wing”. Identify the literal overlapping words. Try a paraphrase outside the domain lexicon. Inspect why cosine may become zero and why IDs settle ties. Propose either vocabulary expansion or testing a local pretrained encoder. Record the result and the remaining failure before updating your portfolio claims.

