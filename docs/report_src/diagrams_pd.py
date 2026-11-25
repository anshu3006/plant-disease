"""Draws every figure for the Plant Disease Detection SE report into ./fig (300 dpi PNG)."""
import datetime as dt
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

from diagrams_se import RED, activity
from phase2_diagrams import AMBER, BLUE, EDGE, GREEN, GREY, INK, PLAIN, VIOLET, arrow, box, canvas, container, save, sequence

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- use case diagram
def use_case():
    fig, ax = canvas(10, 8.4)

    def actor(x, y, name):
        ax.add_patch(plt.Circle((x, y + 7.5), 1.6, fc=PLAIN, ec=EDGE, lw=1.3))
        ax.plot([x, x], [y + 5.9, y + 2.2], color=EDGE, lw=1.3)
        ax.plot([x - 2.4, x + 2.4], [y + 4.6, y + 4.6], color=EDGE, lw=1.3)
        ax.plot([x, x - 2], [y + 2.2, y - 0.6], color=EDGE, lw=1.3)
        ax.plot([x, x + 2], [y + 2.2, y - 0.6], color=EDGE, lw=1.3)
        ax.text(x, y - 3, name, ha="center", va="center", fontsize=10.5, fontweight="bold")

    ax.add_patch(Rectangle((17, 2), 66, 79, fc="#f7f9fc", ec=GREY, lw=1.2))
    ax.text(50, 78.5, "Plant Disease Detection System", ha="center", fontsize=11.5, fontweight="bold")
    ucs = {
        "upload": (32, 71, "Upload / capture leaf photo"),
        "plant": (32, 62, "Choose plant (optional)"),
        "diagnose": (32, 53, "Get diagnosis"),
        "explain": (68, 62, "View Grad-CAM heatmap"),
        "advice": (68, 71, "Read description & treatment"),
        "warn": (68, 53, "Low-confidence warning"),
        "train": (68, 38, "Train & compare models"),
        "field": (68, 28, "Evaluate on field photos"),
        "adapt": (68, 18, "Adapt model to field photos"),
        "install": (32, 36, "Install model in app"),
        "test": (32, 26, "Run tests"),
        "publish": (32, 16, "Publish to GitHub"),
    }
    for k, (x, y, t) in ucs.items():
        ax.add_patch(Ellipse((x, y), 28, 6.2, fc=BLUE if y > 45 else GREEN, ec=EDGE, lw=1.1))
        ax.text(x, y, t, ha="center", va="center", fontsize=9.4)
    actor(7, 58, "Farmer")
    actor(93, 22, "ML Engineer")
    actor(7, 20, "Developer /\nTester")

    def link(p, q):
        ax.plot([p[0], q[0]], [p[1], q[1]], color=EDGE, lw=0.9)

    L = lambda k: (ucs[k][0] - 14, ucs[k][1])
    R = lambda k: (ucs[k][0] + 14, ucs[k][1])
    for k in ["upload", "plant", "diagnose"]:
        link((9.5, 62), L(k))
    for k in ["train", "field", "adapt"]:
        link((90.5, 26), R(k))
    for k in ["install", "test", "publish"]:
        link((9.5, 24), L(k))

    def rel(sa, sb, label):
        arrow(ax, sa, sb, ls=(0, (4, 2)), lw=1)
        ax.text((sa[0] + sb[0]) / 2, (sa[1] + sb[1]) / 2 + 1.7, label, ha="center", fontsize=8.5, color=GREY,
                fontstyle="italic", bbox=dict(fc="white", ec="none", pad=0.2))

    rel(R("diagnose"), L("explain"), "«include»")
    rel(R("diagnose"), (54, 53), "«extend»")
    rel((46, 54.5), L("advice"), "«include»")
    arrow(ax, (68, 34.9), (68, 31.1), ls=(0, (4, 2)), lw=1)
    ax.text(70, 33, "«include»", fontsize=8.5, color=GREY, fontstyle="italic")
    ax.text(50, 3.6, "Blue: app use cases (farmer).  Green: development use cases.", ha="center", fontsize=8.8,
            color=GREY, fontstyle="italic")
    save(fig, "uc_diagram.png")


# ---------------------------------------------------------------- architecture
def architecture():
    fig, ax = canvas(10, 8.0)
    ax.set_ylim(4, 80)
    container(ax, 2, 56, 96, 22, "Training environment (Google Colab, T4 GPU)", fc="#fdf8ee")
    box(ax, 5, 59, 20, 13, "Datasets", ["PlantVillage (54K, 38 cls)", "PlantDoc (field photos)"], fc=AMBER, fs=9.5)
    box(ax, 28, 59, 22, 13, "train.ipynb", ["split, tf.data, augment,", "CNN + 3 backbones"], fc=AMBER, fs=9.5)
    box(ax, 53, 59, 20, 13, "Evaluation", ["metrics, field test,", "adaptation, Grad-CAM"], fc=AMBER, fs=9.5)
    box(ax, 76, 59, 19, 13, "Google Drive", ["models, results.csv,", "figures"], fc=PLAIN, fs=9.5)
    arrow(ax, (25, 65.5), (28, 65.5))
    arrow(ax, (50, 65.5), (53, 65.5))
    arrow(ax, (73, 65.5), (76, 65.5))

    container(ax, 2, 18, 96, 33, "Application (user's laptop or hosted server, CPU)", fc="#f4f7fc")
    box(ax, 5, 34, 26, 11, "Streamlit UI (app.py)", ["upload / camera, plant,", "result, advice, chart"], fc=BLUE, fs=9.5)
    box(ax, 37, 34, 26, 11, "Inference", ["inference.py: crop,", "plant restriction"], fc=BLUE, fs=9.5)
    box(ax, 67, 34, 26, 11, "Explainability", ["gradcam.py:", "heatmap + overlay"], fc=BLUE, fs=9.5)
    box(ax, 5, 21, 26, 9, "disease_info.json", ["38 descriptions + treatments"], fc=PLAIN, fs=9.5)
    box(ax, 37, 21, 57, 9, "models/ : best_model.keras (ResNet50V2 + PlantDoc)", ["class_names.json, model_info.json"], fc=GREEN, fs=9.5)
    arrow(ax, (31, 39.5), (37, 39.5), both=True)
    arrow(ax, (63, 39.5), (67, 39.5))
    arrow(ax, (18, 34), (18, 30), both=True)
    arrow(ax, (55, 34), (55, 30), both=True)
    ax.plot([95, 97], [62, 62], color=EDGE, lw=1.2)
    ax.plot([97, 97], [62, 25.5], color=EDGE, lw=1.2)
    arrow(ax, (97, 25.5), (94, 25.5))
    ax.text(97, 45, "download model files", rotation=90, ha="center", va="center", fontsize=9,
            bbox=dict(fc="white", ec="none", pad=0.4))
    ax.text(5, 12.5, "• Training needs a GPU, so it runs on Colab; the app needs only a CPU.", fontsize=9.5)
    ax.text(5, 8.5, "• The model takes raw 0-255 pixels; scaling and augmentation are layers inside the model file.", fontsize=9.5)
    save(fig, "fig_architecture.png")


# ---------------------------------------------------------------- DFD level 0 and 1
def dfd0():
    fig, ax = canvas(10, 5.6)
    ax.add_patch(Ellipse((50, 28), 28, 22, fc=BLUE, ec=EDGE, lw=1.3))
    ax.text(50, 32, "0.0", ha="center", fontsize=11, fontweight="bold")
    ax.text(50, 27, "Plant Disease\nDetection\nSystem", ha="center", va="center", fontsize=11.5, fontweight="bold")

    def ent(x, y, t):
        ax.add_patch(Rectangle((x, y), 17, 8, fc=PLAIN, ec=EDGE, lw=1.3))
        ax.text(x + 8.5, y + 4, t, ha="center", va="center", fontsize=10.5, fontweight="bold")

    ent(2, 24, "Farmer")
    ent(81, 40, "ML Engineer")
    ent(81, 8, "Public datasets")
    arrow(ax, (19, 30), (36, 30), label="leaf photo,\nplant choice", dy=4.2)
    arrow(ax, (36, 25.5), (19, 25.5), label="diagnosis, confidence,\nheatmap, advice", dy=-4.6)
    arrow(ax, (81, 45), (61, 36), label="training settings", label_pos=0.5, dy=2.5)
    arrow(ax, (63, 32), (81, 41.5), label="results, figures", label_pos=0.6, dy=-3.3)
    arrow(ax, (81, 12), (61, 20), label="images + labels", label_pos=0.5, dy=-3)
    save(fig, "fig_dfd0.png")


def dfd1():
    fig, ax = canvas(10, 7.6)

    def proc(cx, cy, num, name):
        ax.add_patch(Ellipse((cx, cy), 23, 11.5, fc=BLUE, ec=EDGE, lw=1.2))
        ax.text(cx, cy + 2.2, num, ha="center", va="center", fontsize=10, fontweight="bold")
        ax.text(cx, cy - 1.5, name, ha="center", va="center", fontsize=9.6)

    def store(x, y, w, label):
        ax.plot([x, x + w], [y + 6, y + 6], color=EDGE, lw=1.3)
        ax.plot([x, x + w], [y, y], color=EDGE, lw=1.3)
        ax.plot([x, x], [y, y + 6], color=EDGE, lw=1.3)
        ax.text(x + w / 2 + 1, y + 3, label, ha="center", va="center", fontsize=10)

    def ent(x, y, t):
        ax.add_patch(Rectangle((x, y), 15, 7, fc=PLAIN, ec=EDGE, lw=1.3))
        ax.text(x + 7.5, y + 3.5, t, ha="center", va="center", fontsize=10, fontweight="bold")

    ent(2, 63.5, "Datasets")
    proc(32, 67, "1.0", "Prepare data\n(split, augment)")
    proc(66, 67, "2.0", "Train & fine-tune\nmodels")
    store(79, 46, 20, "D1 Model store")
    proc(48, 44, "3.0", "Evaluate & adapt\n(field photos)")
    ent(2, 15, "Farmer")
    proc(32, 22, "4.0", "Preprocess photo\n(crop, plant)")
    proc(66, 22, "5.0", "Predict &\nexplain")
    store(79, 28, 20, "D2 Disease info")
    arrow(ax, (17, 67), (20.5, 67))
    arrow(ax, (43.5, 67), (54.5, 67), label="batches", dy=2.2)
    arrow(ax, (72, 61.6), (86, 52), label="models", dx=4, dy=1.5)
    arrow(ax, (79, 49), (59.5, 45.5), both=True, label="best / adapted model", dy=2.3, fs=9)
    arrow(ax, (36, 61.4), (44, 49.6), label="field test set", dx=-6, dy=0)
    arrow(ax, (17, 19), (20.5, 20.5), label="photo", dy=2.2)
    arrow(ax, (43.5, 22), (54.5, 22), label="224x224", dy=2.2)
    arrow(ax, (92, 46), (72, 27.3), label="model", label_pos=0.35, dx=2, dy=0, fs=9)
    arrow(ax, (79, 31), (77.3, 24.5), label="advice", dx=-3.5, dy=0, fs=9)
    ax.plot([66, 66, 9.5], [16.25, 7, 7], color=EDGE, lw=1.2)
    arrow(ax, (9.5, 7), (9.5, 15))
    ax.text(38, 7, "diagnosis, heatmap, advice", ha="center", va="center", fontsize=9.5,
            bbox=dict(fc="white", ec="none", pad=0.5))
    save(fig, "fig_dfd1.png")


# ---------------------------------------------------------------- activities and sequences
def activities():
    activity("act_diagnose.png", "Activity: Diagnose a leaf photo", [
        ("act", "User uploads or captures a photo"),
        ("act", "User optionally chooses the plant"),
        ("act", "Fix orientation; centre-crop; 224 x 224"),
        ("act", "Model predicts 38 probabilities"),
        ("act", "Restrict to chosen plant; renormalise"),
        ("act", "Grad-CAM for the top class"),
        ("dec", "Confidence >=\nthreshold?", "no", "'Not sure' warning"),
        ("act", "Show diagnosis, advice, top-3 chart"),
    ], 9.8)
    activity("act_train.png", "Activity: Train and compare models", [
        ("act", "Download PlantVillage and PlantDoc"),
        ("dec", "GitHub clone\nsucceeded?", "no", "Use Kaggle mirror"),
        ("act", "Stratified 70/15/15 split"),
        ("act", "Train baseline CNN"),
        ("act", "Stage 1: train head (backbone frozen)"),
        ("act", "Stage 2: fine-tune top 30% (lr 1e-5)"),
        ("act", "Evaluate; save model + results to Drive"),
        ("dec", "All models\ntrained?", "no", "Next backbone"),
        ("act", "Compare models and plot results"),
    ], 10.6)
    activity("act_adapt.png", "Activity: Field evaluation and adaptation", [
        ("act", "Map PlantDoc folders to PlantVillage classes"),
        ("dec", "Folder matched,\nimage readable?", "no", "Skip and report"),
        ("act", "Measure each model on field photos"),
        ("act", "Clone best model"),
        ("act", "Fine-tune on PlantDoc + 6,000 lab images"),
        ("act", "Save best_model.keras + metadata"),
        ("act", "Draw Grad-CAM figures"),
    ], 8.8)


def sequences():
    sequence("seq_diagnose.png",
             ["User", "Streamlit app", "Inference", "Model (Keras)", "Grad-CAM"],
             [
                 (0, 1, "upload photo, choose plant"),
                 (1, 2, "center_crop(image, 224)"),
                 (2, 1, "224x224 image", "reply"),
                 (1, 3, "predict_on_batch(image)"),
                 (3, 1, "38 probabilities", "reply"),
                 (1, 2, "restrict_to_plant(probs, plant)"),
                 (2, 1, "renormalised probs, top class", "reply"),
                 (1, 4, "grad_cam(model, image, class)"),
                 (4, 1, "heatmap", "reply"),
                 ("note", 1, "confidence < threshold → 'Not sure' warning"),
                 (1, 0, "diagnosis, heatmap, advice, top-3", "reply"),
             ], height=8.6, width=10.5)
    sequence("seq_train.png",
             ["Engineer", "Colab notebook", "Datasets (GitHub)", "Google Drive"],
             [
                 (0, 1, "Run all (T4 GPU)"),
                 (1, 2, "git clone PlantVillage, PlantDoc"),
                 (2, 1, "images", "reply"),
                 (1, 1, "split, build pipeline"),
                 ("note", 1, "for each model: CNN, MobileNetV2, ResNet50V2, EfficientNetB0"),
                 (1, 1, "train head, then fine-tune"),
                 (1, 3, "save <model>.keras, results.csv"),
                 (1, 1, "field test; adapt best model"),
                 (1, 3, "best_model.keras, class_names.json, model_info.json"),
                 (1, 0, "comparison plots, confusion matrix, Grad-CAM", "reply"),
             ], height=7.6)


# ---------------------------------------------------------------- data model (ER)
def data_model():
    fig, ax = canvas(10, 6.2)

    def ent(x, y, w, name, attrs, fc=BLUE):
        h = 5 + 2.9 * len(attrs)
        ax.add_patch(Rectangle((x, y - h), w, h, fc=PLAIN, ec=EDGE, lw=1.2))
        ax.add_patch(Rectangle((x, y - 5), w, 5, fc=fc, ec=EDGE, lw=1.2))
        ax.text(x + w / 2, y - 2.5, name, ha="center", va="center", fontsize=10, fontweight="bold")
        for i, a in enumerate(attrs):
            ax.text(x + 1, y - 7 - 2.9 * i, a, fontsize=8.3, family="Consolas", va="center")
        return y - h

    ent(2, 58, 22, "Dataset", ["name", "kind: lab | field", "source URL"], fc=AMBER)
    ent(36, 58, 26, "Image", ["path (PK)", "dataset (FK)", "class (FK)", "split: train|val|test"])
    ent(74, 58, 24, "DiseaseClass", ["name (PK)", "plant, condition", "index (label order)"], fc=GREEN)
    ent(2, 28, 26, "TrainedModel", ["name (PK)", "backbone", "test_acc, field_acc", "params, size_MB, ms/img"], fc=AMBER)
    ent(38, 28, 24, "Prediction", ["photo", "chosen plant", "probabilities[38]", "top class, confidence", "heatmap"])
    ent(74, 22, 24, "DiseaseInfo", ["class (FK)", "description", "treatment"], fc=GREEN)
    arrow(ax, (24, 52), (36, 52), label="1 : N", dy=2)
    arrow(ax, (62, 52), (74, 52), label="N : 1", dy=2)
    arrow(ax, (86, 39), (86, 22), label="1 : 1", dx=4, dy=0)
    arrow(ax, (28, 20), (38, 20), label="1 : N", dy=2)
    arrow(ax, (62, 20), (74, 18), label="N : 1", dy=2)
    arrow(ax, (49, 42), (15, 28.2), label="trained on (N : M)", label_pos=0.55, dy=2.5, ls=(0, (4, 2)))
    ax.text(50, 2, "No database is used: datasets are folders, models are .keras files, and class names / advice are JSON files.",
            ha="center", fontsize=8.6, color=GREY)
    save(fig, "fig_data_model.png")


# ---------------------------------------------------------------- class diagram (modules)
def class_diagram():
    fig, ax = canvas(10, 7.6)

    def cls(x, y, w, name, attrs, ops, fc=BLUE):
        line = 2.75
        h = 4.6 + line * (len(attrs) + len(ops)) + 2.4
        ax.add_patch(Rectangle((x, y - h), w, h, fc=PLAIN, ec=EDGE, lw=1.2))
        ax.add_patch(Rectangle((x, y - 4.6), w, 4.6, fc=fc, ec=EDGE, lw=1.2))
        ax.text(x + w / 2, y - 2.3, name, ha="center", va="center", fontsize=10, fontweight="bold")
        yy = y - 6.2
        for a in attrs:
            ax.text(x + 1, yy, a, fontsize=8, family="Consolas", va="center")
            yy -= line
        ax.plot([x, x + w], [yy + 1.2, yy + 1.2], color=EDGE, lw=0.9)
        yy -= 0.6
        for o in ops:
            ax.text(x + 1, yy, o, fontsize=8, family="Consolas", va="center")
            yy -= line

    cls(30, 75, 40, "«module» app.py", ["- MODEL_DIR, DEFAULT_THRESHOLD", "- class_names, model_info, disease_info"],
        ["+ load_model()  «cached»", "+ load_metadata()  «cached»", "+ pretty(class_name)", "+ norm(text)"], fc=AMBER)
    cls(2, 40, 30, "«module» inference.py", [], ["+ plant_of(class_name)", "+ center_crop(im, size)", "+ restrict_to_plant(p, names, plant)"])
    cls(35, 40, 30, "«module» gradcam.py", [], ["+ grad_cam(model, img, class_idx)", "+ overlay(img, cam, alpha)"])
    cls(68, 40, 30, "keras.Model (loaded)", ["- augment, rescaling, backbone,", "  GAP, dropout, dense(38)"], ["+ predict_on_batch(x)", "+ layers"], fc=GREEN)
    cls(2, 75, 25, "disease_info.json", ["- 38 x {description,", "  treatment}"], [], fc=GREEN)
    cls(73, 75, 25, "model_info / class_names", ["- img_size, threshold", "- 38 names (label order)"], [], fc=GREEN)
    arrow(ax, (30, 66), (27, 66), ls=(0, (4, 2)), lw=0.9)
    arrow(ax, (70, 66), (73, 66), ls=(0, (4, 2)), lw=0.9)
    for x in (17, 50, 83):
        arrow(ax, (50 if x == 50 else (40 if x == 17 else 60), 57.4), (x, 40), ls=(0, (4, 2)), lw=0.9)
    arrow(ax, (65, 33), (68, 33), ls=(0, (4, 2)), lw=0.9)
    ax.text(50, 14, "Dashed arrows: «uses».  The training notebook defines the same grad_cam() and builds the keras.Model.",
            ha="center", fontsize=8.5, color=GREY)
    save(fig, "class_diagram.png")


# ---------------------------------------------------------------- state diagrams
def states():
    fig, ax = canvas(10, 6.0)

    def st(x, y, t, fc=BLUE, w=20):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - 3.2), w, 6.4, boxstyle="round,pad=0,rounding_size=2.5", fc=fc, ec=EDGE, lw=1.1))
        ax.text(x, y, t, ha="center", va="center", fontsize=9.5)

    def start(x, y):
        ax.add_patch(plt.Circle((x, y), 1.3, fc=INK))

    ax.text(2, 57, "(a) Analysis of one photo in the app", fontsize=10.5, fontweight="bold")
    start(4, 46)
    st(17, 46, "Waiting for\nphoto", w=18)
    st(42, 46, "Predicted", fc=AMBER, w=16)
    st(70, 52, "Confident result\n(advice shown)", fc=GREEN, w=24)
    st(70, 40, "Uncertain\n('Not sure')", fc=RED, w=24)
    arrow(ax, (5.3, 46), (8, 46))
    arrow(ax, (26, 46), (34, 46), label="upload", dy=2, fs=8.5)
    arrow(ax, (50, 47.5), (58, 51), label="conf >= t", dy=2, fs=8.5)
    arrow(ax, (50, 44.5), (58, 41), label="conf < t", dy=-2.4, fs=8.5)
    ax.annotate("", xy=(44, 49.4), xytext=(70, 55.3), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1, connectionstyle="arc3,rad=0.3"))
    ax.text(57, 59, "change plant / threshold", fontsize=8.5, ha="center")

    ax.text(2, 27, "(b) Jira issue workflow used for every story and task", fontsize=10.5, fontweight="bold")
    start(4, 16)
    st(20, 16, "To Do\n(backlog / sprint)", w=20)
    st(50, 16, "In Progress", fc=AMBER, w=18)
    st(80, 16, "Done", fc=GREEN, w=16)
    arrow(ax, (5.3, 16), (10, 16))
    arrow(ax, (30, 16), (41, 16), label="start work", dy=2, fs=8.5)
    arrow(ax, (59, 16), (72, 16), label="tests pass", dy=2, fs=8.5)
    ax.annotate("", xy=(22, 12.6), xytext=(48, 12.6), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1, connectionstyle="arc3,rad=-0.4"))
    ax.text(35, 5.8, "blocked / re-planned", fontsize=8.5, ha="center")
    save(fig, "state_diagram.png")


# ---------------------------------------------------------------- deployment diagram
def deployment():
    fig, ax = canvas(10, 5.0)
    container(ax, 2, 6, 44, 42, "«node» Google Colab VM (T4 GPU)", fc="#fdf8ee")
    box(ax, 5, 28, 18, 12, "train.ipynb", ["TensorFlow 2.x", "Keras 3"], fc=AMBER, fs=9.5)
    box(ax, 26, 28, 17, 12, "/content/data", ["PlantVillage,", "PlantDoc"], fc=PLAIN, fs=9.5)
    box(ax, 5, 10, 38, 11, "Google Drive: MyDrive/plant_disease", ["models, results, figures"], fc=PLAIN, fs=9.5)
    container(ax, 52, 6, 46, 42, "«device» Laptop (Windows 11, CPU)", fc="#f4f7fc")
    box(ax, 55, 28, 19, 12, "Streamlit server", ["app.py :8501", ".venv, TF 2.21"], fc=BLUE, fs=9.5)
    box(ax, 77, 28, 18, 12, "Web browser", ["upload / camera"], fc=BLUE, fs=9.5)
    box(ax, 55, 10, 40, 11, "models/ + disease_info.json", ["best_model.keras (371 MB)"], fc=GREEN, fs=9.5)
    arrow(ax, (23, 34), (26, 34), both=True)
    arrow(ax, (14, 28), (14, 21))
    arrow(ax, (43, 15.5), (55, 15.5), label="manual download", dy=2.4, fs=8.5)
    arrow(ax, (74, 34), (77, 34), both=True, label="HTTP", dy=2.6, fs=8.5)
    arrow(ax, (64.5, 28), (64.5, 21), both=True)
    save(fig, "deployment.png")


# ---------------------------------------------------------------- SDLC model
def sdlc():
    fig, ax = canvas(10, 4.8)
    phases = ["Requirements\n(stories)", "Design", "Build", "Train &\nTest", "Review &\nRelease"]
    xs = [10, 29, 48, 67, 86]
    for x, t in zip(xs, phases):
        box(ax, x - 8, 22, 16, 9, t, fc=BLUE, fs=9.5, title_fs=9.5)
    for a, b in zip(xs, xs[1:]):
        arrow(ax, (a + 8, 26.5), (b - 8, 26.5))
    ax.annotate("", xy=(10, 31.2), xytext=(86, 31.2), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.2, connectionstyle="arc3,rad=0.25"))
    ax.text(48, 44.5, "repeat each sprint (Scrum in Jira: plan → daily work → review)", ha="center", fontsize=9.5, color=GREY)
    incs = [("Sprint 1 (R1): model + app", "27 Oct – 02 Nov"), ("Sprint 2 (R2): field photos, GitHub", "03 – 09 Nov"),
            ("Sprint 3: report, Jira, R3 start", "10 – 23 Nov")]
    for i, (t, d) in enumerate(incs):
        box(ax, 4 + i * 32, 4, 29, 10, t, [d], fc=[GREEN, AMBER, PLAIN][i], fs=9, title_fs=9)
    save(fig, "sdlc_model.png")


# ---------------------------------------------------------------- WBS tree
WBS = [
    ("1 Planning", ["1.1 Topic selection", "1.2 Literature & data"]),
    ("2 Data", ["2.1 Pipeline & split", "2.2 PlantDoc mapping"]),
    ("3 Modelling", ["3.1 Baseline CNN", "3.2 Transfer learning", "3.3 Comparison", "3.4 Field adaptation", "3.5 Grad-CAM"]),
    ("4 Web app", ["4.1 Streamlit app", "4.2 Field-photo fixes"]),
    ("5 Integration & test", ["5.1 Integration", "5.2 Testing", "5.3 GitHub release"]),
    ("6 Docs & review", ["6.1 Jira setup", "6.2 SE report", "6.3 Presentation"]),
]


def wbs():
    fig, ax = canvas(11, 5.8)
    box(ax, 33, 48, 44, 7, "Plant Disease Detection using Transfer Learning", fc=AMBER, fs=10, title_fs=10.5)
    n = len(WBS)
    w = 16.5
    gap = (110 - 4 - n * w) / (n - 1)
    ax.plot([2 + w / 2, 2 + w / 2 + (n - 1) * (w + gap)], [43, 43], color=EDGE, lw=1)
    ax.plot([55, 55], [48, 43], color=EDGE, lw=1)
    for i, (head, subs) in enumerate(WBS):
        x = 2 + i * (w + gap)
        ax.plot([x + w / 2, x + w / 2], [43, 40], color=EDGE, lw=1)
        box(ax, x, 34, w, 6, head, fc=BLUE, fs=9, title_fs=9)
        for j, s in enumerate(subs):
            y = 27 - j * 6.6
            ax.plot([x + 1.2, x + 1.2], [34, y + 2.4], color=GREY, lw=0.8)
            ax.plot([x + 1.2, x + 2.2], [y + 2.4, y + 2.4], color=GREY, lw=0.8)
            box(ax, x + 2.2, y, w - 2.2, 4.8, s, fc=PLAIN, fs=7.6, title_fs=7.6)
    save(fig, "wbs.png")


# ---------------------------------------------------------------- Gantt chart
TASKS = [
    ("1", "Topic selection, literature & dataset study", "2026-10-29", "2026-10-31", "All"),
    ("2.1", "Data pipeline, split, augmentation", "2026-10-31", "2026-11-01", "Arnav"),
    ("2.2", "PlantDoc class mapping", "2026-11-01", "2026-11-01", "Anshuman"),
    ("3.1", "Baseline CNN", "2026-11-01", "2026-11-02", "Arnav"),
    ("3.2", "Transfer learning (3 backbones)", "2026-11-01", "2026-11-02", "Anshuman"),
    ("3.3–3.5", "Comparison, field adaptation, Grad-CAM", "2026-11-02", "2026-11-02", "Anshuman"),
    ("4.1", "Streamlit app", "2026-11-01", "2026-11-01", "Aadil"),
    ("4.2", "Plant selector & centre crop", "2026-11-03", "2026-11-03", "Aadil"),
    ("5.1–5.2", "Integration and testing", "2026-11-01", "2026-11-03", "Badri"),
    ("5.3", "GitHub release", "2026-11-03", "2026-11-03", "Badri"),
    ("6.1", "Jira setup & backlog import", "2026-11-12", "2026-11-12", "Badri"),
    ("6.2", "Software Engineering report", "2026-11-12", "2026-11-16", "Aadil"),
    ("6.3", "Presentation & demo", "2026-11-14", "2026-11-16", "Arnav"),
]
MILESTONES = [("M1 App", "2026-11-01", -1, "right"), ("M2 Models", "2026-11-02", 1, "center"),
              ("M3/M4 Field fix, GitHub", "2026-11-03", -1, "left"), ("M5 SE report", "2026-11-16", -1, "right")]
SPRINTS = [("Sprint 1", "2026-10-27", "2026-11-02"), ("Sprint 2", "2026-11-03", "2026-11-09"), ("Sprint 3", "2026-11-10", "2026-11-23")]


def gantt():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    colors = {"All": "#9aa7b8", "Aadil": "#7b61c2", "Anshuman": "#2b5fb3", "Arnav": "#2e8b57", "Badri": "#c27c0e"}
    d = lambda s: dt.datetime.strptime(s, "%Y-%m-%d")
    for k, (name, s, e) in enumerate(SPRINTS):
        ax.axvspan(d(s), d(e) + dt.timedelta(days=1), color=["#f3f6fb", "#fbf7ee", "#f2f8f3"][k], zorder=0)
        ax.text(d(s) + dt.timedelta(hours=6), len(TASKS) - 0.1, name, fontsize=8, color=GREY, va="top")
    for i, (tid, name, s, e, who) in enumerate(TASKS):
        start, end = d(s), d(e) + dt.timedelta(days=1)
        ax.barh(i, (end - start).days, left=start, color=colors[who], height=0.55, zorder=2)
    ax.set_yticks(range(len(TASKS)))
    ax.set_yticklabels([f"{t[0]}  {t[1]}" for t in TASKS], fontsize=8.5)
    for name, day, row, ha in MILESTONES:
        x = d(day) + dt.timedelta(days=1)
        ax.axvline(x, color="#b3261e", lw=0.7, ls=(0, (3, 3)), alpha=0.7)
        ax.plot([x], [-1.0], marker="D", color="#b3261e", ms=6)
        ax.text(x, -1.0 + 0.6 * row, name, fontsize=7.5, color="#b3261e", ha=ha, va="center", bbox=dict(fc="white", ec="none", pad=0.4))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    plt.setp(ax.get_xticklabels(), fontsize=8)
    ax.grid(True, axis="x", color="#e2e2e2", lw=0.7)
    ax.set_axisbelow(True)
    ax.set_ylim(len(TASKS) + 0.2, -2.0)
    ax.set_xlim(d("2026-10-27"), d("2026-11-24"))
    ax.spines[["top", "right"]].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()]
    ax.legend(handles, colors.keys(), loc="lower left", fontsize=8, frameon=False, ncol=5, bbox_to_anchor=(0, -0.16))
    save(fig, "gantt.png")


# ---------------------------------------------------------------- Kanban board (current sprint state)
def kanban(stories):
    cols = [("Backlog (R3)", [s for s in stories if s["status"] == "Proposed"], RED),
            ("In progress", [], AMBER),
            ("Testing", [], BLUE),
            ("Done (R1 + R2)", [s for s in stories if s["status"] == "Implemented"], GREEN)]
    fig, ax = canvas(10, 8.6)
    widths = [24, 13, 13, 45]
    x = 1
    for (title, cards, fc), w in zip(cols, widths):
        ax.add_patch(Rectangle((x, 2), w, 80, fc="#f6f7f9", ec=GREY, lw=1))
        ax.text(x + w / 2, 84, f"{title}  ({len(cards)})", ha="center", fontsize=9.5, fontweight="bold")
        per_col = 2 if w > 30 else 1
        cw = (w - 2 - (per_col - 1)) / per_col
        for k, s in enumerate(cards):
            col, row = k % per_col, k // per_col
            cx, cy = x + 1 + col * (cw + 1), 79 - row * 5.1
            ax.add_patch(FancyBboxPatch((cx, cy - 4.2), cw, 4.2, boxstyle="round,pad=0,rounding_size=0.6", fc=fc, ec=EDGE, lw=0.6))
            label = f"{s['id']} {s['short']}"
            label = label if len(label) <= 33 else label[:31] + "…"
            ax.text(cx + 0.6, cy - 2.1, label, fontsize=6.2, va="center")
            ax.text(cx + cw - 0.6, cy - 2.1, f"{s['sp']}", fontsize=6.6, va="center", ha="right", fontweight="bold")
        x += w + 1
    ax.text(50, -1.5, "Stories only; documentation tasks (Jira setup, report, presentation) are on the Jira board.",
            ha="center", fontsize=8, color=GREY)
    save(fig, "kanban.png")


# ---------------------------------------------------------------- Jira screenshot placeholders
JIRA_SHOTS = [
    ("jira_01_import.png", "CSV import – completed import summary"),
    ("jira_02_backlog.png", "Backlog with Sprint 1, 2, 3 and the R3 backlog"),
    ("jira_03_board.png", "Active sprint board (Sprint 3)"),
    ("jira_04_timeline.png", "Timeline (Gantt) of the five epics"),
    ("jira_05_epic.png", "Epic with its child stories"),
    ("jira_06_story.png", "Story US-15 opened (card, conversation, confirmation)"),
    ("jira_08_velocity.png", "Velocity chart"),
]


def jira_placeholders(folder):
    os.makedirs(folder, exist_ok=True)
    for name, title in JIRA_SHOTS:
        path = os.path.join(folder, name)
        if os.path.exists(path):
            continue  # a real screenshot is already there
        fig, ax = canvas(10, 5.6)
        ax.add_patch(Rectangle((2, 2), 96, 52, fc="#f6f7f9", ec=GREY, lw=1.2, ls=(0, (5, 4))))
        ax.text(50, 32, "Jira screenshot to be added", ha="center", fontsize=16, color=GREY, fontweight="bold")
        ax.text(50, 24, title, ha="center", fontsize=12, color=GREY)
        ax.text(50, 16, f"save as {name}", ha="center", fontsize=10, color=GREY, family="Consolas")
        fig.savefig(path, dpi=150, facecolor="white")
        plt.close(fig)


if __name__ == "__main__":
    import sys

    stories = json.load(open(os.path.join(HERE, "stories.json"), encoding="utf8"))
    for f in os.listdir(os.path.join(HERE, "fig")):
        os.remove(os.path.join(HERE, "fig", f))  # drop the IPFS report's figures
    use_case(); architecture(); dfd0(); dfd1(); activities(); sequences(); data_model()
    class_diagram(); states(); deployment(); sdlc(); wbs(); gantt(); kanban(stories)
    if len(sys.argv) > 1:
        jira_placeholders(sys.argv[1])
    print(sorted(os.listdir(os.path.join(HERE, "fig"))))
