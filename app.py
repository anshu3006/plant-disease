"""Plant disease detection web app.  Run:  streamlit run app.py"""
import json
import pathlib

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

from inference import center_crop, plant_of, restrict_to_plant

ROOT = pathlib.Path(__file__).parent
MODEL_DIR = ROOT / "models"
DEFAULT_THRESHOLD = 0.6
UNKNOWN_PLANT = "Not sure"

st.set_page_config(page_title="Plant Disease Detection", layout="wide")

st.markdown(
    """
    <style>
      #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {display: none;}
      .block-container {max-width: 1100px; padding-top: 2rem; padding-bottom: 3rem;}
      [data-testid="stHeading"] h1 {font-size: 1.9rem; font-weight: 600; padding-bottom: 0;}
      [data-testid="stHeading"] h3 {font-size: 1.1rem; font-weight: 600; padding-bottom: .25rem;}
      .subtitle {color: #5b616b; margin: .25rem 0 1.5rem 0;}
      .result {border: 1px solid #d8dcd6; border-radius: 6px; padding: 1rem 1.25rem; margin-bottom: 1rem;}
      .result .label {color: #5b616b; font-size: .8rem; text-transform: uppercase; letter-spacing: .04em;}
      .result .value {font-size: 1.35rem; font-weight: 600; margin: .1rem 0 .5rem 0;}
      .status {display: inline-block; font-size: .8rem; font-weight: 600; padding: .15rem .55rem;
               border-radius: 4px;}
      .status.ok {background: #e6f1e8; color: #1e5a2b;}
      .status.bad {background: #f8e7e5; color: #8a2a1f;}
      .status.unsure {background: #f3eedf; color: #6b5418;}
      .note {color: #5b616b; font-size: .85rem; border-top: 1px solid #e4e6e2; padding-top: .75rem;
             margin-top: 2rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


def pretty(class_name):
    plant, _, condition = class_name.partition("___")
    plant = plant.replace("_", " ").replace(",", "").strip()
    condition = condition.replace("_", " ").strip()
    return plant, condition


@st.cache_resource
def load_model():
    import keras  # imported here so the page shows quickly
    return keras.models.load_model(MODEL_DIR / "best_model.keras", compile=False)


@st.cache_data
def load_metadata():
    class_names = json.loads((MODEL_DIR / "class_names.json").read_text())
    info_path = MODEL_DIR / "model_info.json"
    model_info = json.loads(info_path.read_text()) if info_path.exists() else {}
    info = json.loads((ROOT / "disease_info.json").read_text(encoding="utf-8"))
    return class_names, model_info, {norm(k): v for k, v in info.items()}


st.title("Plant Disease Detection")
st.markdown(
    '<p class="subtitle">Upload a photo of a single leaf to identify the crop, check for disease '
    "and see recommended treatment.</p>",
    unsafe_allow_html=True,
)

if not (MODEL_DIR / "best_model.keras").exists():
    st.warning("The model file is not available. Copy `best_model.keras` into the `models/` folder "
               "(or mount it into the container) and reload this page.")
    st.stop()

class_names, model_info, disease_info = load_metadata()
plants = sorted({plant_of(c) for c in class_names})

col_input, col_result = st.columns([2, 3], gap="large")

with col_input:
    st.subheader("Leaf photo")
    source = st.radio("Image source", ["Upload", "Camera"], horizontal=True,
                      label_visibility="collapsed")
    file = st.file_uploader("Choose an image (JPG or PNG)", type=["jpg", "jpeg", "png"]) \
        if source == "Upload" else st.camera_input("Take a photo of a leaf")
    chosen = st.selectbox("Plant", [UNKNOWN_PLANT] + plants,
                          help="Selecting the plant noticeably improves accuracy on field photos.")

    with st.expander("Advanced options"):
        threshold = st.slider("Confidence threshold", 0.0, 1.0,
                              float(model_info.get("confidence_threshold", DEFAULT_THRESHOLD)), 0.05)
        show_cam = st.checkbox("Show Grad-CAM heatmap", value=True)
        if model_info:
            st.caption(f"Model: {model_info.get('model', 'unknown')}")

    st.caption("For best results use one leaf, close up, in good light.")

with col_result:
    st.subheader("Result")
    if file is None:
        st.info("No image yet. Upload or capture a leaf photo to see the diagnosis.")
        st.stop()

    from gradcam import grad_cam, overlay  # noqa: E402  (imports TensorFlow)

    model = load_model()
    img_size = model.input_shape[1]
    image = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    crop = center_crop(image, img_size)
    arr = np.asarray(crop, dtype=np.float32)

    with st.spinner("Analysing image..."):
        probs = model.predict_on_batch(arr[None])[0]
        if chosen != UNKNOWN_PLANT:
            probs = restrict_to_plant(probs, class_names, chosen)
        idx = int(np.argmax(probs))
        cam, _, _ = grad_cam(model, arr, idx) if show_cam else (None, None, None)

    plant, condition = pretty(class_names[idx])
    confidence = float(probs[idx])
    info = disease_info.get(norm(class_names[idx]), {})
    healthy = "healthy" in condition.lower()

    if confidence < threshold:
        status = '<span class="status unsure">Low confidence</span>'
    elif healthy:
        status = '<span class="status ok">Healthy</span>'
    else:
        status = '<span class="status bad">Disease detected</span>'

    st.markdown(
        f"""
        <div class="result">
          {status}
          <div class="label" style="margin-top:.75rem">Plant</div>
          <div class="value">{plant}</div>
          <div class="label">Condition</div>
          <div class="value">{condition.capitalize()}</div>
          <div class="label">Confidence</div>
          <div class="value">{confidence:.1%}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if confidence < threshold:
        st.write("The model is not confident about this photo. Try selecting the plant, or use a "
                 "clearer close-up of a single leaf.")
    elif info:
        st.markdown(f"**Description**  \n{info['description']}")
        st.markdown(f"**Recommended action**  \n{info['treatment']}")

    img_cols = st.columns(2 if show_cam else 1)
    img_cols[0].image(crop, caption="Input (centre crop)", width="stretch")
    if show_cam:
        img_cols[1].image(overlay(arr.astype(np.uint8), cam),
                          caption="Grad-CAM: highlighted areas influenced the prediction",
                          width="stretch")

    st.markdown("**Top predictions**")
    top = np.argsort(probs)[::-1][:3]
    st.dataframe(
        pd.DataFrame({
            "Plant": [pretty(class_names[i])[0] for i in top],
            "Condition": [pretty(class_names[i])[1] for i in top],
            "Confidence": [float(probs[i]) for i in top],
        }),
        hide_index=True,
        width="stretch",
        column_config={"Confidence": st.column_config.ProgressColumn(
            "Confidence", format="percent", min_value=0.0, max_value=1.0)},
    )

st.markdown('<p class="note">Results are for guidance only. Confirm serious cases with a local '
            "agricultural extension officer before treating crops.</p>", unsafe_allow_html=True)
