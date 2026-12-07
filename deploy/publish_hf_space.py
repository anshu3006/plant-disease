"""Publish the app to a Hugging Face Docker Space.

Usage:  HF_TOKEN=... python deploy/publish_hf_space.py [<user>/]<space-name> [path/to/best_model.keras]
"""
import pathlib
import shutil
import sys
import tempfile

from huggingface_hub import HfApi

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP_FILES = ["app.py", "inference.py", "gradcam.py", "disease_info.json", "requirements.txt",
             "models/class_names.json", "models/model_info.json", ".streamlit/config.toml"]

SPACE_README = """---
title: Plant Disease Detection
colorFrom: green
colorTo: gray
sdk: docker
app_port: 8501
pinned: false
---

Upload a photo of a single leaf to identify the crop, check for disease and see recommended
treatment. Source: https://github.com/anshu3006/plant-disease
"""

# Same as the main Dockerfile, plus the settings Streamlit needs to run inside the Spaces iframe.
SPACE_DOCKERFILE = (ROOT / "Dockerfile").read_text().replace(
    'CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]',
    'CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", '
    '"--server.enableXsrfProtection=false", "--server.enableCORS=false"]')


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    space_id = sys.argv[1]
    model = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None

    api = HfApi()  # reads HF_TOKEN from the environment
    if "/" not in space_id:  # only a Space name was given: use the token owner's account
        space_id = f"{api.whoami()['name']}/{space_id}"
    api.create_repo(space_id, repo_type="space", space_sdk="docker", exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        stage = pathlib.Path(tmp)
        for rel in APP_FILES:
            (stage / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, stage / rel)
        (stage / "README.md").write_text(SPACE_README, encoding="utf-8")
        (stage / "Dockerfile").write_text(SPACE_DOCKERFILE, encoding="utf-8")
        if model and model.is_file():
            shutil.copy2(model, stage / "models" / "best_model.keras")
        else:
            print(f"WARNING: model file not found ({model}); the Space will run without it.")

        api.upload_folder(repo_id=space_id, repo_type="space", folder_path=str(stage),
                          commit_message="Deploy from Jenkins")

    print(f"Published: https://huggingface.co/spaces/{space_id}")


if __name__ == "__main__":
    main()
