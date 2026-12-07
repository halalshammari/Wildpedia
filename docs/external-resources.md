# External resources

Inspected on 2026-12-07.

- [Ola's original Colab notebook](https://colab.research.google.com/drive/1d-XXsyDHuOZBFSez0FzzrbScQL42kLq2): imported as `ai_model/notebooks/ola_training.ipynb`, with outputs and execution metadata cleared.
- [Shared dataset/project folder](https://drive.google.com/drive/folders/1ktjqJdSHCBNlc2KvcfvYmWHkJy8vVtOD): accessible. `animals.zip` is 687,914,671 bytes according to Drive; it was not downloaded or committed.
- [Training starter source ZIP](https://drive.google.com/file/d/1Pw0VGwNMKG2uyGocepARp7mVviZEy32E/view): imported under `ai_model/`.
- [Model outputs](https://drive.google.com/drive/folders/1l0CSX9ztuYGzsT96ao6dZQM47O7r99NP): checkpoint, class order, metrics and training history.
- [Trained checkpoint](https://drive.google.com/file/d/1JthgNyGKvw6s9D3lVXCiri2S9FMCXUv8/view): 44,889,163 bytes (42.81 MiB). Kept external to avoid binary growth in Git history. Download to `ai_model/models/best_model.pth` locally; it is ignored.

`ai_model/models/resources.json` records exact sizes and SHA-256 checksums of
retrieved output files. Verify the downloaded checkpoint with `shasum -a 256`
(macOS) or `Get-FileHash -Algorithm SHA256` (PowerShell) before use.
The checkpoint was downloaded for size/hash verification, not executed.
Small `class_names.json`, `metrics.json`, and `training_history.csv` files are
tracked. Preserve class ordering when mapping inference outputs to species.
Do not infer a new order from database UUIDs.

Drive may display a download confirmation for the checkpoint. If sharing changes,
ask the file owner to restore access. Training image contents and reuse permissions
have not been independently audited. The original contribution also calls for
review of scientific metadata and image reuse before public distribution.
