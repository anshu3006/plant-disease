// Builds the Software Engineering report for Plant Disease Detection. Usage: node build_pd.js <out.docx> <jira_screenshot_dir>
const fs = require("fs");
const path = require("path");
const {
  AlignmentType, BorderStyle, Document, ImageRun, NumberFormat, Packer, Paragraph, SectionType, StyleLevel,
  Table, TableCell, TableOfContents, TableRow, WidthType,
} = require("docx");
const L = require("./lib");
const D = require("./data");
const { P, H1, H2, H3, bullets, figure, table, centered, run } = L;

const HERE = __dirname;
const FIG = (f) => path.join(HERE, "fig", f);
const SHOTS = process.argv[3] || path.join(HERE, "jira");
const SHOT = (f) => path.join(SHOTS, f);
const stories = JSON.parse(fs.readFileSync(path.join(HERE, "stories.json"), "utf8"));
const TITLE = "Plant Disease Detection using Transfer Learning";
const statusShade = { Implemented: "E2F0D9", Partial: "FFF2CC", Proposed: "FBE4E2" };
const sum = (a) => a.reduce((x, y) => x + y, 0);
const sp = (f) => sum(stories.filter(f).map((s) => s.sp));
const first = (name) => name.split(" ")[0];

// ------------------------------------------------------------------ cover
const noB = { top: { style: BorderStyle.NIL }, bottom: { style: BorderStyle.NIL }, left: { style: BorderStyle.NIL }, right: { style: BorderStyle.NIL } };
const team = [["AADIL MAJEED", "1SI24CS001"], ["ANSHUMAN KATOCH", "1SI24CS018"], ["ARNAV SINGH", "1SI24CS022"], ["BADRI VISHAL", "1SI24CS031"]];
const cover = [
  centered("SIDDAGANGA INSTITUTE OF TECHNOLOGY, TUMAKURU- 3", { bold: true, size: 28 }),
  centered("(An Autonomous institution affiliated to Visvesvaraya Technological University- Belagavi, Approved by AICTE,", { size: 16 }),
  centered("Accredited by NAAC with ‘A++’ Grade, Awarded Diamond College Rating by QS I-GAUGE & ISO 9001:2015 certified)", { size: 16, after: 240 }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(HERE, "tpl", "logo.png")), transformation: { width: 150, height: 140 } })] }),
  centered("AI / ML PROJECT", { bold: true, size: 36, line: 360 }),
  centered("SOFTWARE ENGINEERING REPORT", { bold: true, size: 32, line: 360 }),
  centered("ON", { bold: true, size: 24, line: 360 }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: 300 }, children: [run(`“${TITLE}”`, { bold: true, size: 30 })] }),
  centered("User Story Mapping · SRS · Requirement Modelling · SDLC · WBS · Jira · Software Design", { size: 22, italics: true, after: 160 }),
  centered("submitted in the partial fulfilment of the requirements for V semester,", { size: 24 }),
  centered("Bachelor of Engineering in Computer Science and Engineering", { size: 24, after: 240 }),
  centered("Submitted by", { size: 24, after: 120 }),
  new Table({ alignment: AlignmentType.CENTER, width: { size: 6000, type: WidthType.DXA }, columnWidths: [3600, 2400],
    rows: team.map(([n, u]) => new TableRow({ children: [
      new TableCell({ width: { size: 3600, type: WidthType.DXA }, borders: noB, children: [new Paragraph({ spacing: { after: 40 }, children: [run(n, { bold: true, size: 26 })] })] }),
      new TableCell({ width: { size: 2400, type: WidthType.DXA }, borders: noB, children: [new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { after: 40 }, children: [run(u, { bold: true, size: 26 })] })] }),
    ] })) }),
  centered("Faculty", { size: 24, before: 260, after: 80 }),
  centered("Yamuna H", { bold: true, size: 28, after: 20 }),
  centered("Department of CSE", { size: 24 }),
  centered("SIT, Tumakuru-03", { size: 24, after: 300 }),
  centered("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", { bold: true, size: 28 }),
  centered("2026-27", { bold: true, size: 32 }),
];

const frontTitle = (t, pb) => new Paragraph({ alignment: AlignmentType.CENTER, pageBreakBefore: pb, spacing: { after: 360 }, children: [run(t, { bold: true, size: 32 })] });
const front = [
  frontTitle("ABOUT THIS DOCUMENT"),
  P("This report documents the software engineering of the project titled above: user story mapping and user stories written with the 3 Cs (Card, Conversation, Confirmation), a Software Requirements Specification with uniquely identified functional and non-functional requirements and a traceability matrix, requirement modelling with use cases, scenarios and UML diagrams, the SDLC followed, a work breakdown structure with schedule and Gantt chart, a Kanban board, the management of the project in **Jira**, and the software design document."),
  P("Everything in this report describes the actual system in the project repository (GitHub: anshu3006/plant-disease, branch main) and the actual training results from Google Colab. Each feature is labelled **Implemented**, **Partial** or **Proposed**; proposed items are future work. The same epics, stories, story points and sprints were imported into Jira, so the Jira screenshots in Chapter 8 show the data described here."),
  P("**Project in one paragraph.** A farmer uploads or photographs a plant leaf; a convolutional neural network identifies the plant and one of 38 conditions (26 diseases and 12 healthy classes across 14 crops), shows how confident it is, highlights the part of the leaf it used (Grad-CAM) and gives a short description and treatment. The models were trained with transfer learning on PlantVillage (54,305 lab images) and adapted to real field photos from PlantDoc. The best model reaches 97.1% accuracy on lab images; on real field photos accuracy rose from 26% to 50% through domain adaptation and to 70% when the user names the plant."),
  frontTitle("Table of Contents", true),
  new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" }),
  frontTitle("List of Figures", true),
  new TableOfContents("List of Figures", { hyperlink: true, stylesWithLevels: [new StyleLevel("FigCaption", 1)] }),
  frontTitle("List of Tables", true),
  new TableOfContents("List of Tables", { hyperlink: true, stylesWithLevels: [new StyleLevel("TabCaption", 1)] }),
];

// ------------------------------------------------------------------ chapter 1
const implCount = stories.filter((s) => s.status === "Implemented").length;
const ch1 = [
  H1("Introduction", { first: true }),
  H2("1.1 Purpose"),
  P("The purpose of this report is to present the requirements, models, process and design of the project in the form expected for a software engineering review, to show how each requirement is traced to design elements and tests, and to show how the project was planned and tracked in Jira."),
  H2("1.2 Project Overview"),
  P("Plant diseases reduce crop yields, and farmers often cannot reach an expert quickly. Image classification with deep learning can identify many leaf diseases from a photo. The project builds the full pipeline: data preparation and training on Google Colab (a CNN from scratch and three ImageNet-pretrained networks fine-tuned with transfer learning), evaluation on lab and real field photos, domain adaptation, explainability with Grad-CAM, and a Streamlit web application that gives a diagnosis, a confidence warning and treatment advice."),
  H2("1.3 Scope of this Report"),
  ...bullets([
    "**Chapter 2** – User story mapping: epics, activities, stories, releases R1–R3, story points, sprints, velocity and the Kanban board.",
    "**Chapter 3** – User stories documented with the 3 Cs and Given–When–Then acceptance criteria.",
    "**Chapter 4** – Software Requirements Specification with FR and NFR IDs and the traceability matrix.",
    "**Chapter 5** – Requirement modelling: use case diagram and scenarios, activity, sequence, architecture, DFD, ER, class, state and deployment diagrams.",
    "**Chapter 6** – SDLC model (Scrum) and the activities performed in each phase, with the Git history.",
    "**Chapter 7** – Work breakdown structure, responsibilities, dependencies, milestones and Gantt chart.",
    "**Chapter 8** – Project management in Jira: project set-up, backlog import, sprints, board, timeline and reports.",
    "**Chapter 9** – Software design document; **Chapter 10** – testing and results; **Chapter 11** – implementation status; **Chapter 12** – conclusion.",
  ]),
  H2("1.4 Status Legend and Assumptions"),
  ...table("Status legend", ["Label", "Meaning"], [
    ["**Implemented**", "Working in the repository and covered by tests or demonstrated."],
    ["**Partial**", "Part of the behaviour exists; the rest is future work."],
    ["**Proposed**", "Designed or suggested only; not implemented. Release R3."],
  ], [20, 80], { shade: (r) => ["E2F0D9", "FFF2CC", "FBE4E2"][r] }),
  ...bullets([
    `**Assumption – story points:** estimated by the team on the Fibonacci scale (1, 2, 3, 5, 8); ${stories.length} stories, ${sp(() => true)} points in total.`,
    "**Assumption – sprints:** Sprint 1 (27 Oct – 2 Nov 2026) and Sprint 2 (3 – 9 Nov) were one week; Sprint 3 (10 – 23 Nov) is two weeks to cover the report and the review. Dates before the first commit (topic selection, literature study) are estimates.",
    "**Git dates:** the first commit was made on 1 Nov 2026; its recorded date shows 3 Nov because the commit author e-mail was corrected before publishing.",
    "**Environment:** training on Google Colab with an NVIDIA T4 GPU; the app runs on a Windows 11 laptop (CPU) with Python 3.11 and TensorFlow 2.21.",
  ]),
  H2("1.5 Team and Responsibilities"),
  ...table("Team roles", ["Member", "USN", "Primary responsibility"], [
    ["Anshuman Katoch", "1SI24CS018", "Model training and fine-tuning: transfer learning, field-photo adaptation, Grad-CAM"],
    ["Arnav Singh", "1SI24CS022", "Model training: data pipeline, baseline CNN, ablation, model comparison"],
    ["Aadil Majeed", "1SI24CS001", "Frontend: Streamlit web app, plant selector, advice and warnings"],
    ["Badri Vishal", "1SI24CS031", "Integration and testing: model–app integration, automated tests, GitHub release, Jira"],
  ], [24, 16, 60]),
];

// ------------------------------------------------------------------ chapter 2: story map
const releases = ["R1", "R2", "R3"];
const relName = { R1: "R1 – Working model and app", R2: "R2 – Field-photo robustness and release", R3: "R3 – Future (proposed)" };
const cellFor = (e, r) => stories.filter((s) => s.epic === e && s.release === r).map((s) => `${s.id} ${s.short} (${s.sp})`).join("\n");
const mapRows = releases.map((r) => [`**${relName[r]}**`, ...D.EPICS.map((e) => cellFor(e.n, r)), `**${sp((s) => s.release === r)}**`]);
mapRows.push(["**Epic total**", ...D.EPICS.map((e) => `**${sp((s) => s.epic === e.n)}**`), `**${sp(() => true)}**`]);
const sprintPts = (n) => sp((s) => s.sprint === `PD Sprint ${n}`);

const ch2 = [
  H1("User Story Mapping"),
  P("User story mapping arranges the work along the user's journey. The backbone is made of epics (large goals) and their activities; under them, user stories are placed in release slices: R1 for the minimum working system (trained model and diagnosis app), R2 for robustness on real field photos and publishing, and R3 for proposed future work. Each story carries story points that express relative effort."),
  H2("2.1 Epics and Activities"),
  ...table("Epics of the project", ["Epic", "Name", "User goal", "Activities (backbone)", "Owner"],
    D.EPICS.map((e) => [`EPIC-${e.n}`, `**${e.name}**`, e.goal, e.activities, first(e.owner)]), [9, 19, 34, 26, 12]),
  H2("2.2 User Story Map"),
  P("Epics are columns, releases are rows, story points are in brackets, and totals are given per epic (bottom row) and per release (last column)."),
  ...table("User story map with story points", ["Release", ...D.EPICS.map((e) => `EPIC-${e.n}\n${e.name}`), "Total"], mapRows,
    [12, 16, 17, 17, 18, 16, 7], { size: 14, keep: true, shade: (r, i) => (i === 0 || r === 3 ? "F2F2F2" : null) }),
  H2("2.3 Story Points and Totals"),
  ...table("Story points by epic and release", ["Epic", "R1", "R2", "R3", "Total", "Stories"], [
    ...D.EPICS.map((e) => [`EPIC-${e.n} ${e.name}`, ...releases.map((r) => String(sp((s) => s.epic === e.n && s.release === r))),
      `**${sp((s) => s.epic === e.n)}**`, String(stories.filter((s) => s.epic === e.n).length)]),
    ["**Total**", ...releases.map((r) => `**${sp((s) => s.release === r)}**`), `**${sp(() => true)}**`, `**${stories.length}**`],
  ], [40, 10, 10, 10, 15, 15], { align: [AlignmentType.LEFT, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER] }),
  H2("2.4 Sprints and Velocity"),
  P(`The project was run in Scrum sprints in Jira. Sprint 1 delivered the whole of R1 (${sprintPts(1)} points) because the training notebook and the app were built together before the single long Colab training run. Sprint 2 delivered R2 (${sprintPts(2)} points). Sprint 3 holds documentation tasks and two small R3 stories (${sprintPts(3)} points); the other R3 stories stay in the product backlog. Average velocity over the two completed sprints is ${Math.round((sprintPts(1) + sprintPts(2)) / 2)} points per sprint, so the remaining ${sp((s) => s.release === "R3")} R3 points need about one more sprint at that pace.`),
  ...table("Sprint plan and velocity", ["Sprint", "Dates (2026)", "Goal", "Story points", "Outcome"], [
    ["Sprint 1", "27 Oct – 02 Nov", "Trained model and working diagnosis app (R1)", String(sprintPts(1)), "Completed"],
    ["Sprint 2", "03 – 09 Nov", "Field-photo robustness, demo images, GitHub (R2)", String(sprintPts(2)), "Completed"],
    ["Sprint 3", "10 – 23 Nov", "Jira, SE report, presentation; US-31, US-32", String(sprintPts(3)), "In progress"],
    ["Backlog", "–", "Remaining R3 stories", String(sp((s) => s.release === "R3" && !s.sprint)), "Not started"],
  ], [12, 18, 40, 13, 17]),
  H2("2.5 Kanban Board"),
  P(`The Kanban view shows the state of every story: ${implCount} stories are Done (all of R1 and R2) and the ${stories.filter((s) => s.status === "Proposed").length} R3 stories are in the backlog. The live board in Jira (Figure 8.3) also shows the Sprint 3 documentation tasks, one of which (this report) is In Progress.`),
  ...figure(FIG("kanban.png"), "Kanban board of user stories (current state)", 6.2),
];

// ------------------------------------------------------------------ chapter 3: user stories (3 Cs)
const ch3 = [
  H1("User Stories (3 Cs)"),
  P("Each user story is documented with the 3 Cs. The **Card** states who wants what and why (As a … I want … so that …). The **Conversation** records the details agreed for the story: workflow, rules and how it is realised. The **Confirmation** gives acceptance criteria in Given–When–Then form. Each story lists its requirements, design elements and the tests that verify it (Chapter 10). The same text is in the description of each story in Jira."),
];
for (const e of D.EPICS) {
  ch3.push(H2(`3.${e.n} EPIC-${e.n}: ${e.name}`));
  for (const s of stories.filter((x) => x.epic === e.n)) {
    ch3.push(H3(`${s.id}: ${s.short}`));
    ch3.push(...table(null, null, [
      ["**Release**", s.release, "**Points**", String(s.sp), "**Status**", s.status],
      ["**Assignee**", s.owner, "**Sprint**", s.sprint ? s.sprint.replace("PD ", "") : "Backlog", "**FRs**", s.fr.join(", ")],
      ["**Design**", s.design, "**Tests**", s.tests.length ? s.tests.join(", ") : "–", "", ""],
    ], [12, 24, 11, 19, 10, 24], { size: 17, shade: (r, i) => (r === 0 && i === 5 ? statusShade[s.status] : null) }));
    ch3.push(P(`**Card:** As ${/^[aeiouAEIOU]|^ML/.test(s.role) ? "an" : "a"} ${s.role}, I want ${s.want}, so that ${s.so}.`, { after: 80 }));
    ch3.push(P(`**Conversation:** ${s.conv}`, { after: 80 }));
    ch3.push(P("**Confirmation (acceptance criteria):**", { after: 40, keepNext: true }));
    ch3.push(...table(null, ["#", "Given", "When", "Then"], s.ac.map((a, i) => [String(i + 1), a[0], a[1], a[2]]), [5, 32, 30, 33], { size: 18 }));
  }
}

// ------------------------------------------------------------------ chapter 4: SRS
const frStories = (id) => stories.filter((s) => s.fr.includes(id));
const traceRows = D.FRS.map(([id, title, , , status]) => {
  const ss = frStories(id);
  const tests = [...new Set(ss.flatMap((s) => s.tests))].sort();
  const design = [...new Set(ss.map((s) => s.design))].join("; ");
  return [id, title, ss.map((s) => s.id).join(", ") || "–", design || "–", tests.join(", ") || "–", status];
});
const ch4 = [
  H1("Software Requirements Specification"),
  H2("4.1 Introduction"),
  H3("4.1.1 Purpose"),
  P("This SRS specifies the functional and non-functional requirements of the plant disease detection system. It is the reference for design, implementation and testing; every requirement has a unique ID used in the traceability matrix and in the Jira stories."),
  H3("4.1.2 Project Scope"),
  P("In scope: preparing PlantVillage and PlantDoc data, training and comparing a baseline CNN and three transfer-learning models, evaluating on field photos and adapting the best model, Grad-CAM explanations, and a web application that diagnoses a leaf photo with confidence, warning, advice and an optional plant selector. Out of scope for the delivered version: leaf segmentation, hosted deployment, a compact model file, local-language advice, a mobile app and collecting new field data (proposed requirements FR-24 to FR-30)."),
  H3("4.1.3 Definitions and Acronyms"),
  ...table("Definitions and acronyms", ["Term", "Meaning"], [
    ["CNN", "Convolutional neural network, a deep learning model for images"],
    ["Transfer learning", "Starting from a network trained on another task (ImageNet) and fine-tuning it on the new data"],
    ["Fine-tuning", "Training some pretrained layers further with a small learning rate"],
    ["PlantVillage", "Public dataset of 54,305 leaf images on plain backgrounds, 38 classes, 14 crops"],
    ["PlantDoc", "Public dataset of real field and internet photos of leaves (used for testing and adaptation)"],
    ["Domain adaptation", "Fine-tuning on data from the target setting (field photos) to reduce the drop in accuracy"],
    ["Grad-CAM", "Gradient-weighted Class Activation Mapping: a heatmap of the image regions that drove a prediction"],
    ["Epoch", "One complete pass through the training data"],
    ["Macro F1", "Average F1 score over all classes, giving each class equal weight"],
    ["Colab", "Google Colaboratory, a hosted notebook service with free GPU access"],
    ["Streamlit", "Python framework for building web apps"],
  ], [22, 78]),
  H2("4.2 Overall Description"),
  H3("4.2.1 Product Perspective"),
  P("The system has two parts. The training part is a Jupyter notebook run on Google Colab that produces the model files and all evaluation figures. The application part is a Streamlit web app that loads those files and runs on an ordinary computer without a GPU. They are connected only by three files (best_model.keras, class_names.json, model_info.json)."),
  H3("4.2.2 User Classes"),
  ...table("User classes", ["User class", "Description", "Main capabilities"], [
    ["Farmer / end user", "Person who wants to know what is wrong with a plant", "Upload or capture a photo, choose the plant, read diagnosis, heatmap and advice"],
    ["ML engineer", "Team member who trains and evaluates models", "Run the notebook, compare models, adapt to field photos, export the model"],
    ["Developer / tester", "Team member who integrates and tests", "Install the model in the app, run tests, publish to GitHub"],
  ], [20, 38, 42]),
  H3("4.2.3 Operating Environment"),
  ...bullets([
    "Training: Google Colab with an NVIDIA T4 GPU, TensorFlow 2.x / Keras 3, Google Drive for storage.",
    "Application: Windows, Linux or macOS with Python 3.11, TensorFlow 2.16 or later and Streamlit; a modern web browser; a camera is optional.",
    "Internet is needed for training (dataset and weight downloads) but not for running the app.",
  ]),
  H3("4.2.4 Design and Implementation Constraints"),
  ...bullets([
    "The team's laptops have no GPU, so all training runs on free Colab sessions (GPU time limits apply).",
    "Only the 14 crops and 38 classes of PlantVillage can be recognised.",
    "The trained model file (371 MB) exceeds GitHub's 100 MB limit and is kept out of the repository.",
  ]),
  H3("4.2.5 Assumptions and Dependencies"),
  ...bullets([
    "PlantVillage labels are correct; PlantDoc folders are mapped to PlantVillage classes by name.",
    "Advice in disease_info.json is general guidance, not a replacement for an agricultural expert.",
    "Depends on: TensorFlow/Keras, scikit-learn, NumPy, Pillow, Matplotlib, Streamlit, Google Colab and Drive.",
  ]),
  H2("4.3 Functional Requirements"),
  P("Functional requirements are numbered FR-01 to FR-30. Priority follows MoSCoW (Must, Should, Could). FR-24 to FR-30 belong to release R3 and are proposed."),
  ...table("Functional requirements", ["ID", "Requirement", "Description", "Priority", "Status"],
    D.FRS.map(([id, t, d, p, s]) => [id, `**${t}**`, d, p, s]), [9, 17, 52, 9, 13], { size: 17, shade: (r, i) => (i === 4 ? statusShade[D.FRS[r][4]] : null) }),
  H2("4.4 Non-Functional Requirements"),
  ...table("Non-functional requirements", ["ID", "Category", "Requirement", "Measure / evidence", "Status"],
    D.NFRS, [9, 14, 40, 24, 13], { size: 17, shade: (r, i) => (i === 4 ? (D.NFRS[r][4].startsWith("Not") ? "FBE4E2" : "E2F0D9") : null) }),
  H2("4.5 External Interface Requirements"),
  ...bullets([
    "**User interface:** one Streamlit page with image source choice, file uploader or camera, plant selector, result panel, Grad-CAM image, advice and top-3 chart; sidebar with confidence threshold, heatmap switch and tips.",
    "**Model interface:** Keras model file taking a batch of 224 x 224 x 3 images with raw 0–255 pixels and returning 38 class probabilities.",
    "**File interfaces:** class_names.json (38 names in label order), model_info.json (model name, image size, versions, threshold), disease_info.json (description and treatment per class).",
    "**Data interfaces:** PlantVillage and PlantDoc GitHub repositories (Kaggle mirror as fallback); Google Drive for outputs.",
  ]),
  H2("4.6 Requirement Traceability Matrix"),
  P("The matrix links every functional requirement to the user stories that motivate it, the design elements that realise it and the tests that verify it (test IDs in Chapter 10)."),
  ...table("Requirement traceability matrix", ["FR", "Requirement", "User stories", "Design element", "Tests", "Status"],
    traceRows, [8, 15, 13, 32, 18, 14], { size: 15, shade: (r, i) => (i === 5 ? statusShade[traceRows[r][5]] : null) }),
  P("Non-functional requirements trace to the evidence in their table; NFR-11 (model size) is not met and is addressed by the proposed FR-27."),
];

// ------------------------------------------------------------------ chapter 5: modelling
const ch5 = [
  H1("Requirement Modelling"),
  H2("5.1 Use Case Diagram"),
  P("The use case diagram shows the three actors. Getting a diagnosis always includes the Grad-CAM view and the advice, and is extended by the low-confidence warning when the model is unsure. Training includes the field-photo evaluation."),
  ...figure(FIG("uc_diagram.png"), "Use case diagram", 6.1),
  H2("5.2 Use Case Scenarios"),
  P("Each scenario lists the actor, precondition, main flow, alternate and exception flows and the postcondition, with the stories and requirements it covers."),
];
for (const uc of D.USE_CASES) {
  ch5.push(...table(`${uc.id}: ${uc.name}`, null, [
    ["**Actor**", uc.actor], ["**Precondition**", uc.pre],
    ["**Main flow**", uc.main.map((m, i) => `${i + 1}. ${m}`).join("\n")],
    ["**Alternate / exception**", uc.alt.join("\n")], ["**Postcondition**", uc.post],
    ["**Traceability**", `User stories: ${uc.us}; Requirements: ${uc.fr}`],
  ], [22, 78], { size: 18, keep: true }));
}
ch5.push(
  H2("5.3 Activity Diagrams"),
  P("Activity diagrams show the control flow of the three main processes and their decision points."),
  ...figure(FIG("act_diagnose.png"), "Activity diagram – diagnose a leaf photo", 4.6, 6.4),
  ...figure(FIG("act_train.png"), "Activity diagram – train and compare models", 4.6, 6.8),
  ...figure(FIG("act_adapt.png"), "Activity diagram – field evaluation and adaptation", 4.6, 6.2),
  H2("5.4 Sequence Diagrams"),
  ...figure(FIG("seq_diagnose.png"), "Sequence diagram – diagnosing a photo in the app", 6.1),
  ...figure(FIG("seq_train.png"), "Sequence diagram – training run on Colab", 6.0),
  H2("5.5 System Architecture Diagram"),
  ...figure(FIG("fig_architecture.png"), "System architecture: training environment and application", 6.1),
  H2("5.6 Data Flow Diagrams"),
  ...figure(FIG("fig_dfd0.png"), "Data flow diagram – Level 0 (context)", 6.0),
  ...figure(FIG("fig_dfd1.png"), "Data flow diagram – Level 1", 6.0),
  H2("5.7 ER Diagram (Data and Artefact Model)"),
  P("The system has no database. Its data are image folders, model files and JSON files; the ER diagram shows these entities and their relationships."),
  ...figure(FIG("fig_data_model.png"), "ER diagram of the data and artefact model", 6.0),
  H2("5.8 Class Diagram"),
  ...figure(FIG("class_diagram.png"), "Class (module) diagram of the application", 6.1),
  H2("5.9 State Diagrams"),
  ...figure(FIG("state_diagram.png"), "State diagrams for one analysis and for a Jira issue", 6.1),
  H2("5.10 Deployment Diagram"),
  ...figure(FIG("deployment.png"), "Deployment diagram", 6.1),
);

// ------------------------------------------------------------------ chapter 6: SDLC
const ch6 = [
  H1("SDLC Documentation"),
  H2("6.1 SDLC Model"),
  P("The project followed **Scrum**, an agile, iterative and incremental model, managed in Jira. Requirements were written as user stories in a product backlog, estimated in story points and pulled into one-week sprints. Each sprint went through planning, design, build, training and testing, and review; results of each review (for example the low accuracy on internet photos found after Sprint 1) became new stories for the next sprint. Scrum suits an ML project because the quality of a model is known only after training, so plans must change with results."),
  ...figure(FIG("sdlc_model.png"), "Scrum-based iterative SDLC used in the project", 6.0),
  H2("6.2 SDLC Phases Mapped to the Project"),
  ...table("SDLC phases and project activities", ["Phase", "Activities performed", "Artifacts / evidence"], [
    ["Requirements", "Topic chosen from the activity list; dataset and literature study; epics and user stories with points", "Chapter 2–3; Jira backlog"],
    ["Analysis", "SRS with FR/NFR IDs, MoSCoW priorities, traceability; use cases", "Chapter 4–5"],
    ["Design", "Training pipeline and model design; app architecture; data and file formats; design decisions", "Chapter 5 and 9"],
    ["Implementation (Sprint 1)", "Training notebook, Streamlit app, Grad-CAM, disease info", "Commit 3f69295"],
    ["Training and testing (Sprint 1)", "Smoke test on synthetic data; app flow tests; full Colab training run (~2 hours)", "T-01–T-07, T-12; results.csv"],
    ["Review (end of Sprint 1)", "Team found low confidence on internet photos; measured the cause", "T-10, T-11"],
    ["Implementation (Sprint 2)", "Plant selector, centre crop, demo images, GitHub release", "Commits 1e2586a, e34c446"],
    ["Deployment", "Local deployment: streamlit run app.py with the model in models/; public hosting proposed (R3)", "README; US-33"],
    ["Maintenance", "Zoom slider added then removed after team feedback; model file kept out of Git", "Sprint 2 history"],
  ], [20, 50, 30], { size: 18 }),
  H2("6.3 Version Control History (Git)"),
  P("All code was version-controlled with Git and pushed to GitHub (repository anshu3006/plant-disease, branch main)."),
  ...table("Git commit history", ["Commit", "Date", "Message", "Content"], D.COMMITS, [11, 15, 37, 37], { size: 17 }),
  P("* first committed on 1 Nov 2026; shown as 3 Nov in Git because the author e-mail was corrected before the first push.", { run: { size: 20, italics: true } }),
  H2("6.4 Tools Used Across the SDLC"),
  ...table("Development tools", ["Tool", "Use in the project"], [
    ["Jira Software (Scrum)", "Backlog, story points, sprints, board, timeline and velocity chart"],
    ["Git and GitHub", "Version control, history and sharing"],
    ["Google Colab and Drive", "GPU training; storage of models, results and figures"],
    ["Visual Studio Code / Claude Code", "Editing, local testing and scripting"],
    ["Python 3.11, TensorFlow/Keras, scikit-learn", "Model building, training and evaluation"],
    ["Streamlit", "Web application and automated app tests (AppTest)"],
    ["Microsoft Word, PowerPoint", "Reports and presentation"],
  ], [32, 68]),
];

// ------------------------------------------------------------------ chapter 7: WBS
const ch7 = [
  H1("Work Breakdown Structure and Schedule"),
  H2("7.1 Work Breakdown Structure"),
  P("The work breakdown structure divides the project into six work packages. Each lowest-level task has one deliverable and a responsible member."),
  ...figure(FIG("wbs.png"), "Work breakdown structure", 6.3),
  H2("7.2 WBS Dictionary and Schedule"),
  P("The table can be copied into Microsoft Excel or MS Project (ID, task, deliverable, owner, predecessors, start, finish). The same tasks appear in Jira as stories and tasks with start and due dates."),
  ...table("WBS dictionary with schedule (2026)", ["ID", "Task", "Deliverable", "Owner", "Depends on", "Start", "Finish"], D.WBS_ROWS, [7, 22, 24, 15, 11, 10.5, 10.5], { size: 16 }),
  H2("7.3 Dependencies and Critical Path"),
  ...bullets([
    "Training (3.x) needs the data pipeline (2.1); field evaluation and adaptation (3.4) need the PlantDoc mapping (2.2) and the trained models (3.2).",
    "Integration (5.1) needs the exported model (3.4) and the app (4.1); the field-photo improvements (4.2) were decided from the measurements in testing (5.2).",
    "**Critical path:** 1.2 → 2.1 → 3.2 → 3.4 → 5.1 → 4.2 → 5.3 → 6.1 → 6.2. The Colab training run (3.2–3.4, about 2 hours plus GPU limits) was the largest schedule risk.",
  ]),
  H2("7.4 Team Responsibilities"),
  ...table("Responsibility matrix (R = responsible, C = contributes)", ["Work package", "Anshuman", "Arnav", "Aadil", "Badri"], [
    ["1 Planning and literature", "C", "R", "C", "C"],
    ["2.1 Data pipeline", "C", "R", "", ""],
    ["2.2 PlantDoc mapping", "R", "C", "", ""],
    ["3.1 Baseline CNN, 3.3 comparison", "C", "R", "", ""],
    ["3.2 Transfer learning, 3.4 adaptation, 3.5 Grad-CAM", "R", "C", "", ""],
    ["4 Web app", "", "", "R", "C"],
    ["5.1 Integration, 5.2 testing, 5.3 GitHub", "C", "", "C", "R"],
    ["6.1 Jira", "C", "C", "C", "R"],
    ["6.2 SE report", "C", "C", "R", "C"],
    ["6.3 Presentation and demo", "C", "R", "C", "C"],
  ], [40, 15, 15, 15, 15], { size: 18, align: [AlignmentType.LEFT, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER] }),
  H2("7.5 Gantt Chart and Milestones"),
  ...figure(FIG("gantt.png"), "Gantt chart of the project schedule with sprints", 6.3),
  ...table("Milestones", ["ID", "Milestone", "Date", "Evidence"], D.MILESTONES, [8, 42, 18, 32]),
];

// ------------------------------------------------------------------ chapter 8: Jira
const shot = (f, title) => figure(SHOT(f), title, 6.2, 7.6);
const ch8 = [
  H1("Project Management in Jira"),
  P("The epics, user stories, story points, sprints and tasks of Chapters 2, 3 and 7 were managed in **Jira Software** as a company-managed Scrum project. This chapter describes how the project was set up and shows the Jira views that implement the user story map, the Kanban board, the schedule and the progress reports."),
  H2("8.1 Jira Project Set-up"),
  ...bullets([
    "**Project:** Plant Disease Detection (key PD), template Scrum, company-managed, so that Story Points, Sprint and Parent (epic) are standard fields.",
    "**Issue types:** Epic (5), Story (34) and Task (5). Workflow: To Do → In Progress → Done (Figure 5.12 b).",
    "**Sprints:** PD Sprint 1 (27 Oct – 2 Nov 2026), PD Sprint 2 (3 – 9 Nov), PD Sprint 3 (10 – 23 Nov), created before the import.",
    "**Import:** all issues were imported from one CSV file (docs/jira_import.csv) generated from the same data as this report, with External System Import → CSV.",
    "**Members:** the four team members, assigned by role (Section 1.5).",
  ]),
  H2("8.2 Mapping of Report Artifacts to Jira"),
  ...table("How each software engineering artifact is represented in Jira", ["Artifact in this report", "Jira feature"], [
    ["Epics EPIC-1 to EPIC-5", "Epic issues (key PD-n); stories linked with Parent"],
    ["User stories US-01 to US-34 (Card, Conversation, Confirmation)", "Story issues; summary = card title; description = card, conversation and Given–When–Then criteria"],
    ["Story points", "Story Points field"],
    ["Releases R1, R2, R3", "Labels R1/R2/R3 (and fix versions if used)"],
    ["Iterations / sprints", "Sprints PD Sprint 1–3 on the Scrum board"],
    ["Implemented / Proposed", "Status Done / To Do"],
    ["Team responsibilities", "Assignee"],
    ["Requirements and tests (FR, T IDs)", "Lines in each story description"],
    ["Kanban board", "Active sprint board"],
    ["Gantt chart and milestones", "Timeline view with epic start and due dates"],
    ["Progress tracking", "Velocity chart (story points committed and completed per sprint)"],
  ], [42, 58], { size: 18 }),
  H2("8.3 Jira Screenshots"),
  P("The screenshots below were taken from the team's Jira site (sit-team-csii7ewm.atlassian.net) after the backlog was imported, the sprints were run and every story was assigned to its owner."),
  ...shot("jira_01_import.png", "Jira – list view of the imported epics and stories (EPIC-2 expanded)"),
  ...shot("jira_02_backlog.png", "Jira – backlog: active Sprint 3 and the R3 product backlog"),
  ...shot("jira_03_board.png", "Jira – active sprint board (Kanban) with assignees"),
  ...shot("jira_04_timeline.png", "Jira – timeline (Gantt) of the five epics and sprints"),
  ...shot("jira_05_epic.png", "Jira – EPIC-2 with its child stories and progress"),
  ...shot("jira_06_story.png", "Jira – story US-15 with card, conversation and acceptance criteria"),
  ...shot("jira_08_velocity.png", "Jira – velocity chart (Sprint 1: 75 points, Sprint 2: 12 points)"),
  H2("8.4 Benefits Observed"),
  ...bullets([
    "One backlog kept the user stories, story points and status in one place shared by all four members.",
    "The board made work in progress visible; the timeline showed the dependency of the app on the training run.",
    "The velocity chart gave an objective measure of progress for the review.",
  ]),
];

// ------------------------------------------------------------------ chapter 9: SDD
const ch9 = [
  H1("Software Design Document"),
  H2("9.1 Design Overview"),
  P("The system has a training environment and an application (Section 5.5). The training notebook on Colab prepares the data, trains and evaluates the models and exports a self-contained Keras model with its class list and settings. The Streamlit application loads these files and performs inference, plant restriction and Grad-CAM on a CPU. Preprocessing (scaling) and augmentation are layers inside the model, so the app sends raw pixels and cannot apply the wrong scaling."),
  H2("9.2 Modules and Components"),
  ...table("Modules, files and responsibilities", ["Module", "Files", "Responsibility", "Owner"], D.MODULES, [17, 30, 39, 14], { size: 17 }),
  H2("9.3 Model Design"),
  ...table("Model architecture and training settings", ["Item", "Design"], [
    ["Input", "224 x 224 x 3, raw 0–255 pixels"],
    ["Augmentation (training only)", "RandomFlip (horizontal and vertical), RandomRotation 0.15, RandomZoom 0.15, RandomContrast 0.2, RandomBrightness 0.2"],
    ["Scaling", "Rescaling to [-1, 1] for MobileNetV2 and ResNet50V2; EfficientNetB0 rescales internally"],
    ["Backbones", "MobileNetV2 (2.3 M parameters), ResNet50V2 (23.6 M), EfficientNetB0; ImageNet weights, no top"],
    ["Head", "GlobalAveragePooling2D → Dropout 0.3 → Dense 38 softmax (float32)"],
    ["Baseline CNN", "4 blocks of 2 x Conv3x3 + BatchNorm + MaxPool (32–256 filters) → same head"],
    ["Stage 1", "Backbone frozen; Adam lr 1e-3; 3 epochs"],
    ["Stage 2", "Top 30% of backbone unfrozen, BatchNorm frozen; Adam lr 1e-5; 3 epochs"],
    ["Domain adaptation", "Best model; PlantDoc train + 6,000 PlantVillage images; lr 1e-5; up to 8 epochs"],
    ["Loss and callbacks", "Sparse categorical cross-entropy; ModelCheckpoint (best val_accuracy); EarlyStopping (patience 2)"],
    ["Batch / precision", "Batch 64; mixed float16 on GPU"],
  ], [26, 74], { size: 18 }),
  H2("9.4 Interfaces"),
  H3("9.4.1 Module Functions"),
  ...table("Main functions", ["Function", "Module", "Purpose"], [
    ["load_image(path, label), make_ds(paths, labels)", "notebook", "Decode, resize and batch images"],
    ["build_cnn(), build_transfer(name, augment)", "notebook", "Build baseline and transfer models"],
    ["unfreeze_top(base, fraction)", "notebook", "Unfreeze top layers for stage 2"],
    ["train_transfer(name), evaluate(model, minutes)", "notebook", "Two-stage training; metrics to results.csv"],
    ["load_plantdoc(split), accuracy_on(model, ds)", "notebook", "Field data loading and evaluation"],
    ["grad_cam(model, img, class_idx), overlay(img, cam)", "gradcam.py", "Heatmap and blended image"],
    ["center_crop(im, size), plant_of(name), restrict_to_plant(p, names, plant)", "inference.py", "App preprocessing and plant restriction"],
    ["load_model(), load_metadata()", "app.py", "Cached loading of model and JSON files"],
  ], [44, 16, 40], { size: 17 }),
  H3("9.4.2 User Interface"),
  ...bullets([
    "**Main area:** image source (upload / camera), photo input, plant selector, 'What the model sees' and Grad-CAM images, result box (green healthy, red disease, yellow 'Not sure'), description and treatment, top-3 chart.",
    "**Sidebar:** confidence threshold slider, Grad-CAM switch, tips, model name.",
  ]),
  H2("9.5 Data Design"),
  P("PlantVillage: 54,305 images in 38 class folders, split 70/15/15 (seed 42). PlantDoc: field photos in 28 mapped folders (train and test splits; 236 mapped test photos). Outputs in Google Drive: one .keras file per model, results.csv, real_world_results.csv, classification_report.txt and PNG figures. App files: best_model.keras, class_names.json, model_info.json and disease_info.json."),
  H2("9.6 Key Design Decisions"),
  ...table("Design decisions", ["Decision", "Alternative considered", "Rationale"], D.DECISIONS, [30, 22, 48], { size: 17 }),
  H2("9.7 Technology Stack"),
  ...table("Technology stack", ["Layer", "Technology (version)"], [
    ["Training", "Google Colab (NVIDIA T4), TensorFlow 2.21 / Keras 3.13, scikit-learn, pandas, Matplotlib"],
    ["Application", "Python 3.11.9, TensorFlow 2.21 (CPU), Streamlit 1.66, NumPy, Pillow"],
    ["Data", "PlantVillage (GitHub spMohanty), PlantDoc (GitHub pratikkayal)"],
    ["Project management", "Jira Software (Scrum), Git and GitHub"],
  ], [25, 75]),
];

// ------------------------------------------------------------------ chapter 10: testing
const testStories = (id) => stories.filter((s) => s.tests.includes(id)).map((s) => s.id).join(", ") || "–";
const ch10 = [
  H1("Testing and Results"),
  H2("10.1 Test Strategy"),
  ...bullets([
    "**Smoke tests (T-01, T-02):** every notebook cell runs on a tiny synthetic dataset on a laptop before using Colab GPU time.",
    "**Unit and app tests (T-03–T-09):** model saving and loading, Grad-CAM, data files, and the app's user flows with Streamlit AppTest and simulated uploads.",
    "**Model checks and experiments (T-10–T-13):** the trained model on lab images, field photos and demo images.",
    "**Manual tests (MT):** the app used in the browser by the team.",
  ]),
  H2("10.2 Test Catalogue"),
  ...table("Tests and results", ["ID", "Type", "Scenario", "Stories", "Result"],
    D.TESTS.map((t) => [t[0], t[1], t[2], testStories(t[0]), t[3]]), [8, 15, 50, 13, 14],
    { size: 16, shade: (r, i) => (i === 4 ? (D.TESTS[r][3].startsWith("Planned") ? "FFF2CC" : "E2F0D9") : null) }),
  H2("10.3 Model Results"),
  ...table("Accuracy on PlantVillage test images and PlantDoc field photos", ["Model", "PlantVillage test", "PlantDoc field", "Macro F1", "Params (M)"],
    D.RESULTS, [40, 16, 16, 14, 14], { size: 18, align: [AlignmentType.LEFT, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER, AlignmentType.CENTER] }),
  P("– : value recorded in results.csv on Google Drive but not copied into this table.", { run: { size: 20, italics: true } }),
  ...bullets([
    "Transfer learning beats the from-scratch CNN by 3–4 points on lab images with fewer epochs.",
    "Fine-tuning (stage 2) raised ResNet50V2 validation accuracy from 92.3% to 96.9%.",
    "All models lose most of their accuracy on field photos (9–31%), because PlantVillage images have plain backgrounds. Without augmentation the field accuracy was lowest among the pretrained models (22.0%).",
    "Domain adaptation on PlantDoc nearly doubled field accuracy (26.3% to 49.6%) while keeping 96.9% on lab images.",
  ]),
  H2("10.4 Field-Photo Experiment in the App"),
  ...table("App strategies on the 236 PlantDoc field test photos (T-11)", ["Strategy", "Accuracy", "Used in app"], [
    ["Squash photo to 224 x 224", "47.9%", "No"],
    ["Centre crop", "47.5%", "Yes (keeps leaf shape)"],
    ["Average of 14 crops and flips", "47.9%", "No (14 x slower, no gain)"],
    ["Plant chosen by the user (centre crop)", "69.5%", "Yes"],
  ], [52, 18, 30], { size: 18 }),
  P("These strategies were compared on the same test photos that are reported, so the 69.5% is slightly optimistic; an independent set of field photos would give a fairer estimate."),
  H2("10.5 Summary"),
  P("All automated tests pass. The trained models meet the lab accuracy requirement (NFR-01) and, with the plant selector, the field accuracy requirement (NFR-02). The camera test MT-02 is planned. The main open issue is the model file size (NFR-11), addressed by the proposed US-32."),
];

// ------------------------------------------------------------------ chapter 11/12
const statusRows = stories.map((s) => [s.id, s.short, `EPIC-${s.epic}`, s.release, String(s.sp), s.status]);
const ch11 = [
  H1("Implementation Status"),
  P(`Of ${stories.length} user stories, ${implCount} are implemented (${sp((s) => s.status === "Implemented")} points) and ${stories.filter((s) => s.status === "Proposed").length} are proposed (${sp((s) => s.status === "Proposed")} points). Every R1 and R2 story is implemented; R3 is the future release.`),
  ...table("Status of every user story", ["Story", "Title", "Epic", "Release", "Points", "Status"], statusRows, [10, 42, 12, 11, 10, 15],
    { size: 17, shade: (r, i) => (i === 5 ? statusShade[statusRows[r][5]] : null) }),
];
const ch12 = [
  H1("Conclusion"),
  P(`This report documented the plant disease detection project with the software engineering activities requested: five epics and ${stories.length} user stories (${sp(() => true)} story points) mapped across three releases and written with the 3 Cs; an SRS with 30 functional and 12 non-functional requirements and a traceability matrix; requirement models; the Scrum process with its Git history; the work breakdown structure, schedule, Gantt chart and Kanban board; the management of the backlog and sprints in Jira; and the software design.`),
  P("The delivered system meets its core requirements: transfer-learning models reach 96–97% on lab images, domain adaptation and the plant selector raise accuracy on real field photos to about 70%, and every prediction is explained with Grad-CAM and protected by a confidence warning. The next release (R3) would add leaf segmentation, more field data, a compact model with a public demo, resumable training, local-language advice and an offline mobile app."),
];

// ------------------------------------------------------------------ document
const all = [...ch1, ...ch2, ...ch3, ...ch4, ...ch5, ...ch6, ...ch7, ...ch8, ...ch9, ...ch10, ...ch11, ...ch12];
const doc = new Document({
  creator: "Aadil Majeed, Anshuman Katoch, Arnav Singh, Badri Vishal",
  title: "Software Engineering Report", description: TITLE,
  features: { updateFields: true },
  styles: L.styles, numbering: { config: L.numberingConfig },
  sections: [
    { properties: { page: L.page() }, children: cover },
    { properties: { type: SectionType.NEXT_PAGE, page: L.page(NumberFormat.LOWER_ROMAN) }, footers: { default: L.footer(false) }, children: front },
    { properties: { type: SectionType.NEXT_PAGE, page: L.page(NumberFormat.DECIMAL) }, headers: { default: L.header("Software Engineering Report – Plant Disease Detection") },
      footers: { default: L.footer(true) }, children: all },
  ],
});
Packer.toBuffer(doc).then((buf) => {
  const out = process.argv[2] || path.join(HERE, "pd_raw.docx");
  fs.writeFileSync(out, buf);
  console.log(`wrote ${out} (${(buf.length / 1024).toFixed(0)} KB): ${L.state.figures.length} figures, ${L.state.tables.length} tables`);
});
