# Jira set-up guide (Plant Disease Detection)

`jira_import.csv` holds the whole backlog: **5 epics, 34 stories, 5 tasks**, with story points,
sprints, statuses, assignees, labels (R1/R2/R3) and epic start/due dates. It is generated from the
same data as `Software_Engineering_Report.docx`, so Jira and the report match.

## 1. Create the project (one person, about 5 min)

1. Sign in at <https://www.atlassian.com/software/jira/free> (the free plan allows 10 users).
2. **Create project → Software development → Scrum → Use template**.
3. Choose **Company-managed project** (important: team-managed projects can drop epic links on import).
4. Name: `Plant Disease Detection`, key: `PD`.
5. **Project settings → People**: add Aadil, Anshuman, Arnav and Badri. Each must accept the invite
   *before* the import, otherwise their names cannot be mapped to assignees.

## 2. Create the three sprints (before importing)

On the **Backlog** page click **Create sprint** three times and rename/date them exactly:

| Sprint name | Start | End |
|---|---|---|
| `PD Sprint 1` | 27 Oct 2026 | 02 Nov 2026 |
| `PD Sprint 2` | 03 Nov 2026 | 09 Nov 2026 |
| `PD Sprint 3` | 10 Nov 2026 | 16 Nov 2026 |

(The names must match the CSV's `Sprint` column.)

## 3. Import the CSV

1. Top-right **⚙ Settings → System → External System Import → CSV**
   (or search "CSV import" in Jira settings). You need to be a Jira admin; on the free plan the
   person who created the site is.
2. Choose `docs/jira_import.csv`. **File encoding: UTF-8.**
3. **Date format:** `yyyy-MM-dd`.
4. Import into the existing project **Plant Disease Detection (PD)**.
5. Map the fields:

| CSV column | Jira field |
|---|---|
| Issue ID | Issue Id |
| Parent ID | Parent Id |
| Issue Type | Issue Type |
| Summary | Summary |
| Description | Description |
| Status | Status |
| Priority | Priority |
| Assignee | Assignee |
| Story Points | Story point estimate (or Story Points) |
| Sprint | Sprint |
| Labels (both columns) | Labels |
| Start date | Start date |
| Due date | Due date |

6. Tick **Map field value** for *Status* and *Assignee*. On the next page map each person's name to
   their Jira account, and the statuses `To Do`, `In Progress` and `Done` to the same names.
7. Click **Begin import**. Expect **44 issues** created. Take screenshot 1 here.

## 4. Make the sprint reports work

Jira only draws sprint reports and the velocity chart for sprints that were started and completed:

1. Backlog → **PD Sprint 1 → Start sprint** (keep the dates) → then **Complete sprint**.
2. Same for **PD Sprint 2**.
3. **Start PD Sprint 3** and leave it running (it is the active sprint on the board).

Sprint 3 then shows `TK-04 Software Engineering report` as In Progress, `TK-05` and the two R3
stories as To Do, and `TK-03` as Done.

## 5. Screenshots for the report

Take them with **Win + Shift + S** and save as **PNG** with exactly these names in
`docs/jira_screenshots/` (replace the grey placeholder files that are there now):

| File | What to capture |
|---|---|
| `jira_01_import.png` | Import finished page ("44 issues imported") |
| `jira_02_backlog.png` | **Backlog**: the three sprints and the backlog with the R3 stories |
| `jira_03_board.png` | **Board** of PD Sprint 3: To Do / In Progress / Done columns |
| `jira_04_timeline.png` | **Timeline**: the five epics as bars (expand one epic to show its stories) |
| `jira_05_epic.png` | One epic opened (e.g. EPIC-2) showing its child stories and progress bar |
| `jira_06_story.png` | Story **US-15 Upload a leaf photo for diagnosis** opened: description, story points, assignee, sprint |
| `jira_07_sprint_report.png` | **Reports → Sprint report** for PD Sprint 1 or 2 |
| `jira_08_velocity.png` | **Reports → Velocity report** |

Tips: zoom the browser to 80–90% so each view fits, and crop away the browser tabs.
When the screenshots are in place, the report is rebuilt and they appear in Chapter 8.
