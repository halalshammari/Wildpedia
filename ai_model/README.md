# AI model contribution

Ola's Colab training workflow is in `notebooks/ola_training.ipynb`.
The shared starter's scripts implement dataset inspection, splitting, ResNet18
training and single-image prediction. `README_AR.md` preserves original instructions.
Run scripts from this directory; paths are relative to it.

See [setup](../docs/setup.md) and [external resources](../docs/external-resources.md).
Dataset and weights remain external. `models/` contains recorded small outputs
and a download/checksum manifest. Results were imported, not reproduced by training.

Run `python ai_model/setup_model.py` from the repository root to fetch and verify
the external checkpoint. Run `python ai_model/check_model.py` in the backend's
environment to test actual prediction before starting the demo.
