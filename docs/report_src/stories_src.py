"""Single source for user stories: writes stories.json (report) and the Jira import CSV.
Usage: python stories_src.py <jira_csv_path>
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

EPICS = [
    # n, name, owner, start, due
    (1, "Data Preparation", "Arnav Singh", "2026-10-29", "2026-11-01"),
    (2, "Model Training & Fine-tuning", "Anshuman Katoch", "2026-10-31", "2026-11-02"),
    (3, "Real-World Evaluation & Explainability", "Anshuman Katoch", "2026-11-01", "2026-11-03"),
    (4, "Diagnosis Web App", "Aadil Majeed", "2026-11-01", "2026-11-03"),
    (5, "Integration, Testing & Delivery", "Badri Vishal", "2026-11-01", "2026-11-14"),
]

AN, AR, AA, BV = "Anshuman Katoch", "Arnav Singh", "Aadil Majeed", "Badri Vishal"
S1, S2, S3 = "PD Sprint 1", "PD Sprint 2", "PD Sprint 3"

# id, epic, release, points, status, short, owner, sprint, role, want, so, conversation, ac[(given, when, then)], fr, design, tests
STORIES = [
    ("US-01", 1, "R1", 3, "Implemented", "Automatic dataset download", AR, S1, "ML engineer",
     "the notebook to download PlantVillage and PlantDoc by itself",
     "anyone in the team can start training on a fresh Colab machine without uploading data",
     "Section 3 of train.ipynb clones PlantVillage (raw/color, 38 class folders) and PlantDoc from GitHub with git clone --depth 1. If the GitHub download fails, a Kaggle mirror is downloaded with kagglehub and the 'color' folder is located automatically. Data goes to Colab's temporary disk, so it is downloaded again after a restart (a few minutes).",
     [("a fresh Colab runtime with internet", "section 3 runs", "PlantVillage and PlantDoc folders exist and their paths are printed"),
      ("GitHub is unreachable", "the PlantVillage clone fails", "the Kaggle mirror is used and training continues")],
     ["FR-01"], "train.ipynb §3 (run, git clone, kagglehub)", ["T-01"]),
    ("US-02", 1, "R1", 2, "Implemented", "Stratified train/val/test split", AR, S1, "ML engineer",
     "the images split 70/15/15 with the same class proportions in each part",
     "test accuracy is measured on images the model never saw and every disease is represented",
     "All image paths are listed per class folder; sklearn train_test_split with stratify and random_state 42 makes the split, first 70/30 then 50/50 of the remainder. The class name list is saved as class_names.json so the app uses the same label order.",
     [("the 54,305 PlantVillage images", "the split runs", "about 38,000 train, 8,100 validation and 8,100 test images are created with matching class proportions"),
      ("the split has run", "class_names.json is written", "it lists the 38 classes in the order used for labels")],
     ["FR-02"], "train.ipynb §4", ["T-01", "T-12"]),
    ("US-03", 1, "R1", 3, "Implemented", "Fast image loading pipeline", AR, S1, "ML engineer",
     "images decoded, resized to 224 x 224 and batched in parallel",
     "the GPU is never waiting for data and an epoch takes under 2 minutes",
     "load_image decodes JPEG/PNG with tf.io.decode_image (3 channels) and resizes to 224 x 224, keeping raw 0-255 values; each model rescales internally, so the app needs no preprocessing. make_ds builds a tf.data pipeline with parallel map, batch 64 and prefetch.",
     [("the training set", "one epoch runs on a T4 GPU", "594 steps finish in about 100-140 seconds"),
      ("a PNG with an alpha channel", "it is loaded", "it is converted to 3 channels without error")],
     ["FR-03"], "train.ipynb §4 (load_image, make_ds)", ["T-01", "T-12"]),
    ("US-04", 1, "R1", 2, "Implemented", "Data augmentation", AR, S1, "ML engineer",
     "random flips, rotation, zoom, contrast and brightness during training",
     "the model generalises better and copes with photos that are not perfectly centred or lit",
     "make_augment returns Keras preprocessing layers (RandomFlip both directions, RandomRotation 0.15, RandomZoom 0.15, RandomContrast 0.2, RandomBrightness 0.2). They are part of the model, active only when training=True, so evaluation and the app see the original image.",
     [("a model with augmentation", "it predicts in the app", "augmentation layers do nothing (inference mode)"),
      ("the same image twice in training", "it passes through the model", "a different random transformation is applied each time")],
     ["FR-04"], "train.ipynb §5 (make_augment)", ["T-01"]),
    ("US-05", 1, "R1", 3, "Implemented", "PlantDoc class mapping", AN, S1, "ML engineer",
     "PlantDoc's field-photo folders mapped to the matching PlantVillage classes",
     "the PlantVillage-trained models can be tested and fine-tuned on real field photos",
     "PLANTDOC_MAP maps 28 PlantDoc folder names to (crop, disease) keywords; pv_class finds the PlantVillage class containing both. Folders without a match are skipped and listed. Every image is opened with PIL verify() first and broken files are dropped.",
     [("a PlantDoc folder with a PlantVillage equivalent", "load_plantdoc runs", "its images get that class label"),
      ("an unknown folder or a corrupt image", "load_plantdoc runs", "it is skipped and reported instead of crashing training")],
     ["FR-05"], "train.ipynb §11 (PLANTDOC_MAP, load_plantdoc)", ["T-01", "T-02"]),
    ("US-06", 2, "R1", 5, "Implemented", "Baseline CNN from scratch", AR, S1, "ML engineer",
     "a CNN trained from random weights as a baseline",
     "we can show how much transfer learning improves accuracy and training time",
     "build_cnn stacks four blocks of two 3x3 convolutions with batch normalisation and max pooling (32, 64, 128, 256 filters), then global average pooling, dropout 0.3 and a 38-way softmax. Trained 8 epochs with Adam (lr 1e-3).",
     [("the PlantVillage split", "the custom CNN is trained", "its test accuracy is recorded in results.csv (92.7%)")],
     ["FR-06"], "train.ipynb §5, §7 (build_cnn)", ["T-12"]),
    ("US-07", 2, "R1", 8, "Implemented", "Two-stage fine-tuning of 3 backbones", AN, S1, "ML engineer",
     "MobileNetV2, ResNet50V2 and EfficientNetB0 fine-tuned from ImageNet weights",
     "we get high accuracy with little data and training time and can compare architectures",
     "build_transfer loads each backbone without its top, freezes it and adds GAP, dropout 0.3 and a 38-way softmax. Stage 1 trains the head for 3 epochs (Adam 1e-3); stage 2 unfreezes the top 30% of the backbone with BatchNorm frozen and trains 3 epochs at 1e-5. Mixed precision is used on the GPU.",
     [("an ImageNet backbone", "stage 1 finishes", "validation accuracy is about 90-92%"),
      ("stage 1 has finished", "stage 2 fine-tunes the top layers", "validation accuracy rises (ResNet50V2: 92.3% to 96.9%)")],
     ["FR-07"], "train.ipynb §5, §6, §8 (build_transfer, unfreeze_top, train_transfer)", ["T-12"]),
    ("US-08", 2, "R1", 3, "Implemented", "Checkpoints and early stopping", AN, S1, "ML engineer",
     "the best epoch of every model saved to Google Drive as training runs",
     "nothing is lost if Colab disconnects or the GPU limit is reached",
     "fit() uses ModelCheckpoint (best val_accuracy) and EarlyStopping (patience 2, restore best weights). OUT is MyDrive/plant_disease, so every .keras file, results.csv and plot survives a disconnect. A full restart still retrains every model (resume is proposed in US-31).",
     [("training is running", "a model finishes", "<model>.keras and an updated results.csv are in Drive"),
      ("validation accuracy stops improving for 2 epochs", "training continues", "it stops early and keeps the best weights")],
     ["FR-08"], "train.ipynb §6 (fit, evaluate)", ["T-01"]),
    ("US-09", 2, "R1", 3, "Implemented", "Augmentation ablation", AR, S1, "ML engineer",
     "a MobileNetV2 trained without augmentation",
     "we can measure what augmentation does, especially on field photos",
     "train_transfer('MobileNetV2', augment=False) repeats the same two-stage training without augmentation layers. It is controlled by RUN_ABLATION and appears in results.csv as MobileNetV2_noaug.",
     [("RUN_ABLATION is True", "section 9 runs", "MobileNetV2_noaug is trained and compared (lab 97.1%, field 22.0% vs 27.1% with augmentation)")],
     ["FR-09"], "train.ipynb §9", ["T-12"]),
    ("US-10", 2, "R1", 5, "Implemented", "Model comparison and metrics", AR, S1, "ML engineer",
     "accuracy, macro F1, size, speed, curves and a confusion matrix for every model",
     "we can choose the best model and explain the trade-offs in the report",
     "evaluate() computes test accuracy, macro F1, parameters, file size and ms per image and appends to results.csv. Section 10 plots accuracy/size/speed bars and validation curves, and prints the classification report and a normalised 38 x 38 confusion matrix for the best model.",
     [("all models are trained", "section 10 runs", "model_comparison.png, training_curves.png, confusion_matrix.png and classification_report.txt are saved"),
      ("results.csv", "the best model is chosen", "it is the one with the highest test accuracy (ResNet50V2, 97.1%)")],
     ["FR-10"], "train.ipynb §6, §10 (evaluate)", ["T-12"]),
    ("US-11", 3, "R1", 3, "Implemented", "Field-photo evaluation", AN, S1, "ML engineer",
     "every model tested on PlantDoc field photos as well as PlantVillage",
     "we know how the models behave on real photos, not only lab images",
     "accuracy_on() runs each trained model on the 236 mapped PlantDoc test photos. The table real_world_results.csv shows the large drop from lab to field accuracy (for example ResNet50V2 97.1% to 26.3%).",
     [("trained models", "section 11 runs", "a table with PlantVillage and PlantDoc accuracy per model is shown and saved")],
     ["FR-11"], "train.ipynb §11 (accuracy_on)", ["T-12"]),
    ("US-12", 3, "R1", 5, "Implemented", "Domain adaptation on field photos", AN, S1, "ML engineer",
     "the best model fine-tuned on PlantDoc photos mixed with PlantVillage images",
     "the app's model works better on real photos without forgetting lab images",
     "The best model is cloned and trained (lr 1e-5) on PlantDoc train plus a random 6,000-image PlantVillage sample; early stopping uses the PlantVillage validation set. The result ResNet50V2_plantdoc is saved as best_model.keras with class_names.json and model_info.json.",
     [("the best PlantVillage model", "domain adaptation runs", "field accuracy rises from 26.3% to 49.6% while lab accuracy stays at 96.9%"),
      ("adaptation has finished", "section 13 runs", "best_model.keras, class_names.json and model_info.json are in Drive")],
     ["FR-12"], "train.ipynb §12, §13", ["T-12"]),
    ("US-13", 3, "R1", 5, "Implemented", "Grad-CAM heatmaps", AN, S1, "ML engineer",
     "a heatmap showing which part of the leaf led to the prediction",
     "we can check the model looks at lesions, not the background, and explain results",
     "grad_cam() runs the model layer by layer, records the last convolutional feature map (the layer before global average pooling), and weights it by the mean gradient of the class score. overlay() blends the heatmap (jet colour map) onto the photo. Figures are saved for PlantVillage and PlantDoc samples.",
     [("an image and a model", "grad_cam runs", "a heatmap in 0-1, the class index and the probabilities are returned"),
      ("section 14 runs", "the plots are drawn", "gradcam_plantvillage.png and gradcam_plantdoc.png are saved")],
     ["FR-13"], "train.ipynb §14; gradcam.py", ["T-03"]),
    ("US-14", 3, "R2", 3, "Implemented", "Measure app strategies on field photos", BV, S2, "tester",
     "app-side strategies measured on all 236 PlantDoc test photos",
     "we add only changes that really improve accuracy on internet photos",
     "A script compared squash-resize (47.9%), center crop (47.5%), averaging 14 crops and flips (47.9%) and restricting predictions to the known plant (66.5-69.5%). Only the plant restriction helped; multi-crop averaging was rejected because it was 14 times slower with no gain.",
     [("the trained model and 236 field photos", "each strategy is evaluated", "accuracy for each strategy is recorded and the best is chosen")],
     ["FR-19", "FR-20"], "evaluation script (not in repo); README table", ["T-11"]),
    ("US-15", 4, "R1", 5, "Implemented", "Upload a leaf photo for diagnosis", AA, S1, "farmer",
     "to upload a photo of a leaf and see the plant, the disease and the confidence",
     "I can find out what is wrong with my crop quickly",
     "The Streamlit page accepts JPG/PNG uploads. The image is EXIF-rotated, converted to RGB, cropped and resized to the model's input size. The result shows the plant and condition with confidence: green for healthy, red for a disease. The model is cached with st.cache_resource so only the first prediction is slow.",
     [("a clear photo of a diseased tomato leaf", "it is uploaded", "the app shows the plant, disease name and confidence"),
      ("a healthy leaf", "it is uploaded", "the app shows 'Healthy' in green")],
     ["FR-14", "FR-15"], "app.py", ["T-06", "MT-01"]),
    ("US-16", 4, "R1", 2, "Implemented", "Camera capture", AA, S1, "farmer",
     "to take the photo with my device's camera from the app",
     "I do not need to save a picture before uploading it",
     "A radio button switches between 'Upload a photo' and 'Use camera'; the camera option uses st.camera_input and the same prediction path.",
     [("a device with a camera", "the user chooses Use camera and takes a photo", "the photo is analysed like an upload")],
     ["FR-14"], "app.py (st.camera_input)", ["MT-02"]),
    ("US-17", 4, "R1", 3, "Implemented", "Disease description and treatment", AA, S1, "farmer",
     "a short description of the disease and what to do about it",
     "I know how to treat or protect the crop",
     "disease_info.json holds a description and treatment for all 38 classes. Keys are normalised (lower case, letters and digits only) so they match class names exactly. Advice is shown only when the prediction is above the confidence threshold.",
     [("a confident prediction of Potato late blight", "the result is shown", "the description and treatment for late blight appear"),
      ("any of the 38 classes", "its info is looked up", "a description and treatment exist")],
     ["FR-16"], "disease_info.json; app.py", ["T-04", "T-06"]),
    ("US-18", 4, "R1", 3, "Implemented", "Low-confidence warning", AA, S1, "farmer",
     "the app to say when it is not sure instead of giving a confident wrong answer",
     "I do not act on wrong advice",
     "If the top probability is below the threshold (default 0.6 from model_info.json, adjustable with a sidebar slider) the app shows a yellow 'Not sure' warning with the best guess and tips, and hides the treatment advice.",
     [("a prediction with 31% confidence and threshold 0.6", "the result is shown", "a 'Not sure' warning appears and no treatment is shown"),
      ("the threshold slider set to 0", "the same photo is analysed", "the diagnosis and treatment are shown")],
     ["FR-17"], "app.py (threshold slider)", ["T-06", "T-07"]),
    ("US-19", 4, "R1", 2, "Implemented", "Top-3 predictions chart", AA, S1, "farmer",
     "to see the three most likely diseases",
     "I can judge close alternatives myself",
     "A horizontal bar chart lists the three classes with the highest probability, labelled 'Plant – condition'.",
     [("any analysed photo", "the result is shown", "a chart with the top 3 classes and their confidence appears")],
     ["FR-18"], "app.py (st.bar_chart)", ["T-06"]),
    ("US-20", 4, "R1", 2, "Implemented", "Grad-CAM in the app", AA, S1, "farmer",
     "to see where on the leaf the model looked",
     "I can trust the result or notice that it looked at the background",
     "The photo the model sees is shown next to its Grad-CAM overlay (red = important). A sidebar checkbox hides the heatmap. When the user chooses a plant, the heatmap explains the class chosen after the restriction.",
     [("an analysed photo with 'Show Grad-CAM' ticked", "the result is shown", "the heatmap overlay appears next to the photo")],
     ["FR-13"], "app.py; gradcam.py (class_idx)", ["T-03", "T-06"]),
    ("US-21", 4, "R2", 5, "Implemented", "Plant selector", AA, S2, "farmer",
     "to tell the app which plant the leaf is from",
     "it does not confuse my crop's disease with a look-alike disease of another crop",
     "A dropdown lists the 14 plants plus 'I don't know'. restrict_to_plant() sets the probabilities of other plants' classes to zero and renormalises. On the 236 PlantDoc field photos this raised accuracy from 47.5% to 69.5%.",
     [("a field photo of potato late blight", "the user chooses Potato", "only potato classes can be predicted (Late blight, 70.5% to 73.3%)"),
      ("'I don't know' selected", "a photo is analysed", "all 38 classes are considered")],
     ["FR-19"], "app.py; inference.py (plant_of, restrict_to_plant)", ["T-08", "T-09", "T-11"]),
    ("US-22", 4, "R2", 1, "Implemented", "Center crop instead of squashing", AA, S2, "farmer",
     "my photo cropped to a square instead of being stretched",
     "the leaf keeps its shape",
     "center_crop() takes the largest centred square and resizes it to 224 x 224; the app shows this crop as 'What the model sees'. A zoom slider was tried and removed at the team's request.",
     [("a 4:3 photo", "it is analysed", "the centred square is used and shown without distortion")],
     ["FR-20"], "inference.py (center_crop)", ["T-09"]),
    ("US-23", 5, "R1", 3, "Implemented", "Model files integration", BV, S1, "developer",
     "the app to load the trained model with its class list and settings",
     "the app and the notebook always agree on labels, image size and threshold",
     "The app reads models/best_model.keras, class_names.json and model_info.json (model name, image size, versions, threshold). If the model is missing, it shows how to get it from Colab and stops. The image size is read from the model's input shape.",
     [("the three files in models/", "the app starts", "it loads the model and shows the upload page"),
      ("no model file", "the app starts", "an error explains how to copy the files from Google Drive")],
     ["FR-21"], "app.py (load_model, load_metadata)", ["T-05", "T-10"]),
    ("US-24", 5, "R1", 3, "Implemented", "Notebook smoke test", BV, S1, "tester",
     "every notebook cell run on a tiny synthetic dataset on a laptop",
     "bugs are found before spending hours of Colab GPU time",
     "A test script builds fake PlantVillage and PlantDoc folders (5 classes of random images, one unknown folder, one corrupt file), shrinks the configuration (96 px, 1 epoch) and executes every code cell of train.ipynb in order.",
     [("the synthetic dataset", "all code cells are executed", "every cell finishes without error ('ALL CELLS OK')")],
     ["FR-01", "FR-05", "FR-08"], "test script (scratch); notebook_src/build_notebook.py", ["T-01", "T-02"]),
    ("US-25", 5, "R1", 2, "Implemented", "App flow tests", BV, S1, "tester",
     "the app's start, upload, warning and diagnosis paths tested automatically",
     "changes to the app do not break the user flow",
     "Streamlit's AppTest runs app.py with a simulated upload and checks for exceptions, the info message, the success/error result, the warning at a high threshold, and the advice text.",
     [("a model and a simulated upload", "the app runs with threshold 0", "a diagnosis with advice is shown and no exception occurs"),
      ("threshold 0.99", "the app runs", "the 'Not sure' warning is shown")],
     ["FR-15", "FR-17"], "streamlit.testing AppTest (scratch)", ["T-05", "T-06", "T-07"]),
    ("US-26", 5, "R2", 1, "Implemented", "Sample test images", BV, S2, "presenter",
     "a folder of test photos the model handles well",
     "the demo works reliably during the review",
     "test_images/ holds 4 PlantVillage and 4 PlantDoc photos named after their correct class, with a README giving the predictions, sources and the note that they were hand-picked.",
     [("the test_images folder", "each photo is analysed with 'I don't know'", "all 8 are predicted correctly (70-100% confidence)")],
     ["FR-22"], "test_images/", ["T-13"]),
    ("US-27", 5, "R2", 2, "Implemented", "GitHub repository and README", BV, S2, "team member",
     "the code, instructions and results on GitHub",
     "the work is backed up, shareable and usable on our resumes",
     "The repository anshu3006/plant-disease (branch main) contains the notebook, app, modules, disease info, test images, README and report outline. The 371 MB model file and datasets are excluded by .gitignore.",
     [("the local repository", "it is pushed", "GitHub shows the code and README; no model file or dataset is uploaded")],
     ["FR-23"], "README.md; .gitignore", ["T-14"]),
    # ---- R3: proposed
    ("US-28", 1, "R3", 8, "Proposed", "More field training photos", AR, "", "ML engineer",
     "more real field photos per class",
     "field accuracy improves beyond 50% without the plant selector",
     "PlantDoc has only about 2,300 training photos for 28 matched classes. Collect and label more photos (team, farmers, other datasets) for the classes with the lowest field accuracy.",
     [("an enlarged field dataset", "the model is adapted again", "unaided field accuracy is higher than 49.6%")],
     ["FR-30"], "proposed", []),
    ("US-29", 3, "R3", 8, "Proposed", "Automatic leaf segmentation", AN, "", "ML engineer",
     "the leaf cut out from the background before classification",
     "busy backgrounds no longer confuse the model",
     "Add a segmentation model (for example a U-Net or SAM-based cropper) before the classifier and measure field accuracy again.",
     [("a field photo with soil and other plants", "it is analysed", "only the leaf region is passed to the classifier")],
     ["FR-24"], "proposed", []),
    ("US-30", 4, "R3", 5, "Proposed", "Advice in Kannada and Hindi", AA, "", "farmer",
     "the disease name and advice in my language",
     "I understand the advice without English",
     "Add translated disease_info files and a language selector.",
     [("Kannada selected", "a result is shown", "the name and advice are in Kannada")],
     ["FR-28"], "proposed", []),
    ("US-31", 2, "R3", 3, "Proposed", "Resume training after disconnect", AN, S3, "ML engineer",
     "Run all to skip models already saved in Drive",
     "a Colab disconnect does not cost hours of retraining",
     "Before training a model, load <model>.keras from Drive if it exists; save histories and results to JSON and reload them.",
     [("three models already in Drive", "Run all restarts", "only the remaining models are trained")],
     ["FR-25"], "proposed", []),
    ("US-32", 5, "R3", 2, "Proposed", "Compact model file", BV, S3, "developer",
     "the model saved without optimizer state",
     "it fits free hosting limits and GitHub",
     "Re-save best_model.keras with include_optimizer=False (expected about 95 MB instead of 371 MB) and check predictions are unchanged.",
     [("best_model.keras", "it is re-saved", "the file is under 100 MB and gives identical predictions")],
     ["FR-27"], "proposed", []),
    ("US-33", 5, "R3", 5, "Proposed", "Public demo on Hugging Face Spaces", BV, "", "farmer",
     "to open the app from a link without installing anything",
     "anyone can try it from a phone or laptop",
     "Create a Streamlit Space with app.py, gradcam.py, inference.py, disease_info.json, requirements.txt and the compact model.",
     [("the Space is built", "a user opens the link", "the upload page appears and predicts")],
     ["FR-26"], "proposed", []),
    ("US-34", 4, "R3", 8, "Proposed", "Offline mobile app", AA, "", "farmer",
     "the detector on my phone without internet",
     "I can use it in the field",
     "Convert the model to TensorFlow Lite (quantised MobileNetV2 for size) and build a mobile app.",
     [("a phone without network", "a leaf photo is taken", "the diagnosis appears on the phone")],
     ["FR-29"], "proposed", []),
]

# documentation / project tasks (Jira tasks, not user stories)
TASKS = [
    ("TK-01", "Choose project topic and study literature", "All team", S1, "Done", "2026-10-29", "2026-10-31"),
    ("TK-02", "Train all models on Google Colab (T4 GPU)", AN, S1, "Done", "2026-11-01", "2026-11-02"),
    ("TK-03", "Set up Jira project and import backlog", BV, S3, "Done", "2026-11-12", "2026-11-12"),
    ("TK-04", "Software Engineering report with Jira evidence", AA, S3, "In Progress", "2026-11-12", "2026-11-16"),
    ("TK-05", "Prepare review presentation and demo", AR, S3, "To Do", "2026-11-14", "2026-11-16"),
]


def to_json():
    out = []
    for s in STORIES:
        (sid, epic, rel, sp, status, short, owner, sprint, role, want, so, conv, ac, fr, design, tests) = s
        out.append(dict(id=sid, epic=epic, release=rel, sp=sp, status=status, short=short, owner=owner, sprint=sprint,
                        role=role, want=want, so=so, conv=conv, ac=[list(a) for a in ac], fr=fr, design=design, tests=tests))
    with open(os.path.join(HERE, "stories.json"), "w", encoding="utf8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return out


JIRA_STATUS = {"Implemented": "Done", "Partial": "In Progress", "Proposed": "To Do"}


def to_jira(path):
    cols = ["Issue ID", "Parent ID", "Issue Type", "Summary", "Description", "Status", "Priority", "Assignee",
            "Story Points", "Sprint", "Labels", "Labels", "Start date", "Due date", "Labels"]
    owner_label = lambda name: "owner-" + name.split()[0].lower() if name and name != "All team" else "owner-team"
    rows = []
    for n, name, owner, start, due in EPICS:
        rows.append([f"E{n}", "", "Epic", f"EPIC-{n}: {name}",
                     f"Epic {n} of the Plant Disease Detection project. Owner: {owner}.",
                     "In Progress", "High", owner,  # every epic still has proposed R3 stories
 "", "", "plant-disease", f"EPIC-{n}", start, due])
    for s in STORIES:
        (sid, epic, rel, sp, status, short, owner, sprint, role, want, so, conv, ac, fr, design, tests) = s
        desc = [f"*Card:* As a {role}, I want {want}, so that {so}.", "",
                f"*Conversation:* {conv}", "", "*Confirmation (acceptance criteria):*"]
        desc += [f"# *Given* {g}, *when* {w}, *then* {t}." for g, w, t in ac]
        desc += ["", f"*Requirements:* {', '.join(fr)}", f"*Design:* {design}",
                 f"*Tests:* {', '.join(tests) if tests else 'none yet (proposed)'}", f"*Release:* {rel}"]
        prio = "High" if rel == "R1" else ("Medium" if rel == "R2" else "Low")
        rows.append([sid, f"E{epic}", "Story", f"{sid} {short}", "\n".join(desc), JIRA_STATUS[status], prio, owner,
                     str(sp), sprint, rel, "plant-disease", "", ""])
    for tid, title, owner, sprint, status, start, due in TASKS:
        rows.append([tid, "E5", "Task", f"{tid} {title}", title + ".", status, "Medium",
                     "" if owner == "All team" else owner, "", sprint, "docs", "plant-disease", start, due])
    # owner label (last column) so assignees can be bulk-set after teammates join Jira
    owners = {f"E{n}": owner for n, _, owner, _, _ in EPICS}
    owners.update({s[0]: s[6] for s in STORIES})
    owners.update({t[0]: t[2] for t in TASKS})
    rows = [r + [owner_label(owners[r[0]])] for r in rows]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    st = to_json()
    n = to_jira(sys.argv[1]) if len(sys.argv) > 1 else 0
    pts = lambda r: sum(s["sp"] for s in st if s["release"] == r)
    print(f"{len(st)} stories, {sum(s['sp'] for s in st)} points (R1 {pts('R1')}, R2 {pts('R2')}, R3 {pts('R3')}); {n} Jira rows")
