// Project facts used across the report (verified against the repository anshu3006/plant-disease and the Colab results).
const EPICS = [
  { n: 1, name: "Data Preparation", goal: "Get clean, split and augmented lab and field images ready for training", activities: "Acquire datasets · Split · Augment · Map field classes", owner: "Arnav Singh" },
  { n: 2, name: "Model Training & Fine-tuning", goal: "Train a baseline and fine-tune pretrained CNNs, and compare them", activities: "Baseline · Transfer learning · Checkpoint · Compare", owner: "Anshuman Katoch" },
  { n: 3, name: "Real-World Evaluation & Explainability", goal: "Know how the model behaves on real photos and why it predicts what it does", activities: "Field test · Domain adaptation · Grad-CAM", owner: "Anshuman Katoch" },
  { n: 4, name: "Diagnosis Web App", goal: "Let a farmer get a diagnosis and advice from a leaf photo", activities: "Capture photo · Diagnose · Explain · Advise", owner: "Aadil Majeed" },
  { n: 5, name: "Integration, Testing & Delivery", goal: "Connect the model to the app, test everything and publish it", activities: "Integrate · Test · Publish", owner: "Badri Vishal" },
];

// id, title, description, priority (MoSCoW), status
const FRS = [
  ["FR-01", "Dataset acquisition", "The training notebook shall download PlantVillage (38 classes) and PlantDoc automatically, with a Kaggle mirror as fallback for PlantVillage.", "Must", "Implemented"],
  ["FR-02", "Data split", "The system shall split PlantVillage 70/15/15 into train, validation and test sets, stratified by class with a fixed seed, and save the class order as class_names.json.", "Must", "Implemented"],
  ["FR-03", "Image pipeline", "The system shall decode images to 3 channels, resize them to 224 x 224 and batch them (64) with parallel loading; models shall accept raw 0-255 pixels.", "Must", "Implemented"],
  ["FR-04", "Data augmentation", "Training shall apply random flips, rotation, zoom, contrast and brightness inside the model, active only during training.", "Should", "Implemented"],
  ["FR-05", "Field data mapping", "The system shall map PlantDoc field-photo folders to matching PlantVillage classes, skip unmatched folders and drop unreadable images.", "Should", "Implemented"],
  ["FR-06", "Baseline model", "The system shall train a CNN from scratch as a baseline.", "Should", "Implemented"],
  ["FR-07", "Transfer learning", "The system shall fine-tune MobileNetV2, ResNet50V2 and EfficientNetB0 (ImageNet weights) in two stages: head only, then the top 30% of the backbone with BatchNorm frozen.", "Must", "Implemented"],
  ["FR-08", "Checkpointing", "Training shall keep the best epoch by validation accuracy, stop early after 2 epochs without improvement and save every model and result to Google Drive.", "Must", "Implemented"],
  ["FR-09", "Augmentation ablation", "The system shall train one model without augmentation for comparison.", "Could", "Implemented"],
  ["FR-10", "Evaluation metrics", "The system shall report test accuracy, macro F1, parameters, file size and inference time per model, training curves, a per-class report and a confusion matrix.", "Must", "Implemented"],
  ["FR-11", "Field evaluation", "The system shall measure every model's accuracy on PlantDoc field photos.", "Should", "Implemented"],
  ["FR-12", "Domain adaptation", "The system shall fine-tune the best model on PlantDoc plus a PlantVillage sample and save it with its class list and metadata as the app model.", "Should", "Implemented"],
  ["FR-13", "Explainability", "The system shall produce a Grad-CAM heatmap for a prediction, in the notebook and in the app.", "Should", "Implemented"],
  ["FR-14", "Photo input", "The app shall accept a JPG/PNG upload or a camera photo and correct its orientation from EXIF data.", "Must", "Implemented"],
  ["FR-15", "Diagnosis display", "The app shall show the plant, condition and confidence, marking healthy results in green and diseases in red.", "Must", "Implemented"],
  ["FR-16", "Disease advice", "The app shall show a description and treatment for each of the 38 classes.", "Should", "Implemented"],
  ["FR-17", "Low-confidence warning", "When confidence is below an adjustable threshold (default 0.6) the app shall show a 'Not sure' warning with the best guess and hide the advice.", "Must", "Implemented"],
  ["FR-18", "Top-3 predictions", "The app shall chart the three most likely classes.", "Could", "Implemented"],
  ["FR-19", "Plant selector", "The app shall let the user choose the plant (14 plants or 'I don't know') and restrict predictions to that plant's classes.", "Should", "Implemented"],
  ["FR-20", "Centre crop", "The app shall use the largest centred square of the photo instead of stretching it, and show what the model sees.", "Could", "Implemented"],
  ["FR-21", "Model integration", "The app shall load best_model.keras, class_names.json and model_info.json, and explain how to obtain them if they are missing.", "Must", "Implemented"],
  ["FR-22", "Demo images", "The repository shall include sample PlantVillage and PlantDoc photos with their correct labels.", "Could", "Implemented"],
  ["FR-23", "Source control and documentation", "Code and instructions shall be published on GitHub without the large model file or datasets.", "Should", "Implemented"],
  ["FR-24", "Leaf segmentation", "The system should separate the leaf from the background before classification.", "Could", "Proposed"],
  ["FR-25", "Resume training", "The notebook should skip models already saved in Drive after a restart.", "Could", "Proposed"],
  ["FR-26", "Hosted demo", "The app should be available from a public link (Hugging Face Spaces).", "Could", "Proposed"],
  ["FR-27", "Compact model", "The model file should be saved without optimizer state (under 100 MB).", "Could", "Proposed"],
  ["FR-28", "Local languages", "Advice should be available in Kannada and Hindi.", "Could", "Proposed"],
  ["FR-29", "Offline mobile app", "The detector should run on a phone without internet (TensorFlow Lite).", "Could", "Proposed"],
  ["FR-30", "More field data", "More labelled field photos should be collected for weak classes.", "Could", "Proposed"],
];

// id, category, requirement, measure / evidence, status
const NFRS = [
  ["NFR-01", "Accuracy (lab)", "Transfer-learning models shall reach at least 95% test accuracy on PlantVillage.", "ResNet50V2 97.1%, EfficientNetB0 96.5%, MobileNetV2 96.1%; app model 96.9%", "Met"],
  ["NFR-02", "Accuracy (field)", "With the plant known, accuracy on PlantDoc field photos shall be at least 60%.", "69.5% with plant selector; 47.5% without (T-11)", "Met"],
  ["NFR-03", "Explainability", "Every app prediction can show which image region it used.", "Grad-CAM overlay (T-03, T-06)", "Met"],
  ["NFR-04", "Safety of advice", "The app shall not give confident advice for uncertain predictions.", "Threshold warning (T-07)", "Met"],
  ["NFR-05", "Training reliability", "A Colab disconnect shall not lose finished models or results.", "Checkpoints and CSV in Google Drive", "Met"],
  ["NFR-06", "Reproducibility", "Splits and training are repeatable: fixed seed 42, notebook generated from one source file.", "SEED = 42; notebook_src/build_notebook.py", "Met"],
  ["NFR-07", "Training time", "Full training of all models shall fit in one free Colab session.", "About 2 hours on a T4 GPU (~100-140 s per epoch)", "Met"],
  ["NFR-08", "Usability", "One page; plain-language results, tips and warnings.", "app.py; MT-01", "Met"],
  ["NFR-09", "Portability", "The app runs on Windows, Linux or macOS with Python 3.11 and TensorFlow 2.16 or later, on CPU.", "Tested on Windows 11, TensorFlow 2.21 (CPU)", "Met"],
  ["NFR-10", "Maintainability", "Code is split into app, Grad-CAM and inference modules with automated tests.", "app.py, gradcam.py, inference.py; T-01-T-07", "Met"],
  ["NFR-11", "Model size", "The app model should be small enough for free hosting and GitHub (< 100 MB).", "best_model.keras is 371 MB (includes optimizer state)", "Not met (FR-27)"],
  ["NFR-12", "Attribution", "Dataset sources are credited wherever their images are used.", "test_images/README.md", "Met"],
];

// id, type, scenario, result
const TESTS = [
  ["T-01", "Automated (notebook)", "All code cells of train.ipynb run on a synthetic 5-class dataset with reduced settings (96 px, 1 epoch)", "Pass"],
  ["T-02", "Automated (notebook)", "PlantDoc loading skips an unknown folder and a corrupt image file", "Pass"],
  ["T-03", "Automated (unit)", "Model saved and re-loaded from .keras; Grad-CAM returns heatmap, class index and probabilities summing to 1", "Pass"],
  ["T-04", "Automated (unit)", "disease_info.json has an entry for all 38 classes", "Pass"],
  ["T-05", "Automated (app)", "App starts with a model and no photo: shows the upload prompt, no exception", "Pass"],
  ["T-06", "Automated (app)", "Simulated upload with threshold 0: diagnosis, advice, Grad-CAM and top-3 chart shown", "Pass"],
  ["T-07", "Automated (app)", "Simulated upload with threshold 0.99: 'Not sure' warning shown, advice hidden", "Pass"],
  ["T-08", "Automated (unit)", "Plant list derived from class names has the 14 expected plants", "Pass"],
  ["T-09", "Automated (app)", "Real PlantDoc potato late-blight photo: 'I don't know' 70.5%, Potato selected 73.3% (correct)", "Pass"],
  ["T-10", "Model check", "Trained app model on 6 PlantVillage images: 6 of 6 correct (4 with 98-100% confidence)", "Pass"],
  ["T-11", "Experiment", "236 PlantDoc test photos: squash 47.9%, centre crop 47.5%, 14-view averaging 47.9%, plant known 66.5-69.5%", "Measured"],
  ["T-12", "Experiment (Colab)", "PlantVillage test accuracy of all models and field accuracy (Table 10.2)", "Pass (>= 95% for pretrained models)"],
  ["T-13", "Model check", "8 sample images in test_images/: all predicted correctly (70-100%)", "Pass"],
  ["T-14", "Repository check", "GitHub repo contains no model file, dataset or secrets; commits authored by the team account only", "Pass"],
  ["MT-01", "Manual (browser)", "Team runs the app locally and analyses uploaded photos", "Pass"],
  ["MT-02", "Manual (browser)", "Camera capture with a laptop webcam", "Planned – not yet executed"],
];

// model, PlantVillage test, PlantDoc field, macro F1, params (M)
const RESULTS = [
  ["CustomCNN (from scratch)", "92.7%", "9.3%", "–", "–"],
  ["MobileNetV2", "96.1%", "27.1%", "0.949", "2.3"],
  ["ResNet50V2", "97.1%", "26.3%", "0.962", "23.6"],
  ["EfficientNetB0", "96.5%", "30.5%", "–", "–"],
  ["MobileNetV2 without augmentation", "97.1%", "22.0%", "–", "–"],
  ["ResNet50V2 + PlantDoc adaptation (app model)", "96.9%", "49.6%", "–", "23.6"],
];

const USE_CASES = [
  { id: "UC-01", name: "Diagnose a leaf photo", actor: "Farmer / user", pre: "App running with the trained model in models/.",
    main: ["User opens the app and uploads a leaf photo (or takes one with the camera).", "User optionally chooses the plant.", "System centre-crops and resizes the photo to 224 x 224.", "System predicts class probabilities; restricts them to the chosen plant if any.", "System shows plant, condition, confidence, Grad-CAM and top-3 chart.", "If confident, system shows the description and treatment."],
    alt: ["4a. Confidence below threshold: 'Not sure' warning with best guess; advice hidden.", "1a. File is not JPG/PNG: upload refused by the file picker."],
    post: "User has a diagnosis with an explanation, or a clear warning.", us: "US-15–US-22", fr: "FR-13–FR-20" },
  { id: "UC-02", name: "Train and compare models", actor: "ML engineer", pre: "Google Colab with a T4 GPU and Google Drive access.",
    main: ["Engineer opens train.ipynb and selects Run all.", "Notebook downloads PlantVillage and PlantDoc.", "Notebook splits data and builds the pipeline.", "Notebook trains the baseline CNN and fine-tunes three backbones (and the ablation).", "Notebook saves each model and appends results.csv in Drive.", "Notebook plots comparisons and the confusion matrix."],
    alt: ["2a. GitHub download fails: Kaggle mirror used.", "4a. Colab disconnects: finished models remain in Drive; run again."],
    post: "Trained models, results and figures are in MyDrive/plant_disease.", us: "US-01–US-10", fr: "FR-01–FR-10" },
  { id: "UC-03", name: "Evaluate on field photos and adapt", actor: "ML engineer", pre: "Models from UC-02 exist.",
    main: ["Notebook maps PlantDoc folders to PlantVillage classes.", "Notebook measures each model on PlantDoc test photos.", "Notebook fine-tunes the best model on PlantDoc + 6,000 PlantVillage images.", "Notebook saves best_model.keras, class_names.json and model_info.json.", "Notebook draws Grad-CAM figures."],
    alt: ["1a. Folder without a match or corrupt image: skipped and reported."],
    post: "App model handles field photos better (26% to 50%).", us: "US-05, US-11–US-13", fr: "FR-05, FR-11–FR-13" },
  { id: "UC-04", name: "Install the trained model in the app", actor: "Developer", pre: "Training finished; files in Google Drive.",
    main: ["Developer downloads the three model files into models/.", "Developer runs streamlit run app.py.", "App loads the model, class list and settings."],
    alt: ["3a. Files missing: app shows how to obtain them and stops.", "3b. TensorFlow version mismatch: install the version in model_info.json."],
    post: "App is ready to diagnose.", us: "US-23", fr: "FR-21" },
  { id: "UC-05", name: "Test and publish", actor: "Tester / developer", pre: "Code changes made.",
    main: ["Tester runs the notebook smoke test and app flow tests.", "Tester checks the model on sample and field photos.", "Developer commits and pushes to GitHub without large files."],
    alt: ["1a. A test fails: fix and repeat before pushing."],
    post: "Tested code is on GitHub.", us: "US-14, US-24–US-27", fr: "FR-22, FR-23" },
];

const COMMITS = [
  ["3f69295", "01 Nov 2026*", "Add plant disease detection project", "Notebook, app, Grad-CAM, disease info, README, report outline"],
  ["1e2586a", "03 Nov 2026", "Add plant selector for field photos", "Plant selector, centre crop, inference module; model files ignored"],
  ["e34c446", "03 Nov 2026", "Add sample PlantVillage and PlantDoc test images", "8 demo images with labels and credits"],
];

const WBS_ROWS = [
  // id, task, deliverable, owner, depends, start, end
  ["1.1", "Topic selection", "Chosen project from the activity list", "All", "–", "29 Oct", "29 Oct"],
  ["1.2", "Literature and dataset study", "PlantVillage/PlantDoc, transfer-learning papers", "Arnav, Anshuman", "1.1", "29 Oct", "31 Oct"],
  ["2.1", "Data pipeline and split", "Download, split, tf.data, augmentation", "Arnav", "1.2", "31 Oct", "01 Nov"],
  ["2.2", "PlantDoc mapping", "Field-photo class mapping", "Anshuman", "1.2", "01 Nov", "01 Nov"],
  ["3.1", "Baseline CNN", "Custom CNN results", "Arnav", "2.1", "01 Nov", "02 Nov"],
  ["3.2", "Transfer learning (3 backbones)", "Fine-tuned models", "Anshuman", "2.1", "01 Nov", "02 Nov"],
  ["3.3", "Ablation and comparison", "results.csv, plots, confusion matrix", "Arnav", "3.1, 3.2", "02 Nov", "02 Nov"],
  ["3.4", "Field evaluation and adaptation", "best_model.keras (M2)", "Anshuman", "2.2, 3.2", "02 Nov", "02 Nov"],
  ["3.5", "Grad-CAM", "Heatmap figures", "Anshuman", "3.4", "02 Nov", "02 Nov"],
  ["4.1", "Streamlit app", "Upload, diagnosis, advice, warning (M1)", "Aadil", "2.1", "01 Nov", "01 Nov"],
  ["4.2", "Field-photo improvements", "Plant selector, centre crop (M3)", "Aadil", "3.4, 5.2", "03 Nov", "03 Nov"],
  ["5.1", "Integration of model and app", "App loads trained model", "Badri", "3.4, 4.1", "02 Nov", "03 Nov"],
  ["5.2", "Testing", "Smoke test, app tests, field measurement", "Badri", "4.1, 5.1", "01 Nov", "03 Nov"],
  ["5.3", "GitHub release", "Public repository (M4)", "Badri", "5.2", "03 Nov", "03 Nov"],
  ["6.1", "Jira setup and backlog import", "Jira project", "Badri", "5.3", "12 Nov", "12 Nov"],
  ["6.2", "Software Engineering report", "This document (M5)", "Aadil", "6.1", "12 Nov", "16 Nov"],
  ["6.3", "Presentation and demo", "Slides, demo images", "Arnav", "6.2", "14 Nov", "16 Nov"],
];

const MILESTONES = [
  ["M1", "Working app with placeholder model tested", "01 Nov 2026", "Commit 3f69295"],
  ["M2", "Models trained; app model saved", "02 Nov 2026", "Colab results (results.csv)"],
  ["M3", "Field-photo improvement (plant selector)", "03 Nov 2026", "Commit 1e2586a"],
  ["M4", "Code published on GitHub", "03 Nov 2026", "Commit e34c446"],
  ["M5", "Software Engineering report and Jira", "16 Nov 2026", "Planned"],
];

const MODULES = [
  ["Training notebook", "train.ipynb (generated from notebook_src/build_notebook.py)", "Download, split, pipeline, models, training, evaluation, field test, adaptation, Grad-CAM, export", "Anshuman, Arnav"],
  ["Web app", "app.py", "Streamlit page: input, plant selector, prediction, warning, advice, Grad-CAM, top-3 chart", "Aadil"],
  ["Explainability", "gradcam.py", "grad_cam() and overlay() shared with the notebook", "Anshuman"],
  ["Inference helpers", "inference.py", "plant_of(), center_crop(), restrict_to_plant()", "Aadil, Badri"],
  ["Knowledge base", "disease_info.json", "Description and treatment for 38 classes", "Aadil"],
  ["Model artefacts", "models/ (best_model.keras, class_names.json, model_info.json)", "Trained model, label order, image size, versions, threshold", "Anshuman"],
  ["Tests and demo data", "test scripts; test_images/", "Smoke test, app tests, field measurement; 8 labelled demo photos", "Badri"],
];

const DECISIONS = [
  ["Transfer learning from ImageNet backbones", "Train only from scratch", "Pretrained features reach 96-97% in 6 epochs; the from-scratch CNN reached 92.7% in 8."],
  ["Two-stage fine-tuning with BatchNorm frozen", "Unfreeze everything at once", "Avoids destroying pretrained features with large early gradients; ResNet50V2 rose from 92.3% to 96.9% in stage 2."],
  ["Preprocessing inside the model (raw 0-255 input)", "Preprocess in the app", "The app cannot apply the wrong scaling; one model file is self-contained."],
  ["Train on Google Colab, run the app on CPU", "Train on the laptop", "Laptop has no GPU; Colab T4 trains all models in about 2 hours."],
  ["Adapt the best model on PlantDoc", "Use the PlantVillage model as is", "Field accuracy rose from 26.3% to 49.6% with lab accuracy kept at 96.9%."],
  ["Plant selector in the app", "Multi-crop averaging (TTA)", "Measured on 236 field photos: plant selector +22 points, TTA +0 points and 14x slower."],
  ["Confidence threshold warning", "Always show the top class", "Prevents confident wrong advice on unfamiliar photos."],
  ["Streamlit for the user interface", "Flask + HTML / mobile app", "A full web UI in one Python file; easy to host on Hugging Face Spaces."],
  ["Keep the model file out of Git", "Commit the model", "371 MB exceeds GitHub's 100 MB limit; the notebook reproduces it."],
];

module.exports = { EPICS, FRS, NFRS, TESTS, RESULTS, USE_CASES, COMMITS, WBS_ROWS, MILESTONES, MODULES, DECISIONS };
