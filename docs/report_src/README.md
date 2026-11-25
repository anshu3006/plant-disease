# Report source

Rebuild after adding Jira screenshots to `../jira_screenshots/` (Node 18+, Python with matplotlib, Microsoft Word):

```bash
cd docs/report_src
npm install docx@9
python stories_src.py ../jira_import.csv      # stories.json + Jira CSV (only if stories changed)
python diagrams_pd.py ../jira_screenshots      # diagrams (only if they changed)
node build_pd.js "%CD%\pd_raw.docx" "%CD%\..\jira_screenshots"
powershell -ExecutionPolicy Bypass -File finish.ps1 -Raw "%CD%\pd_raw.docx" -Docx "%CD%\..\Software_Engineering_Report.docx" -Pdf "%CD%\..\Software_Engineering_Report.pdf"
```
