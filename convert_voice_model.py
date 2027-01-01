import torch
import resemblyzer
from pathlib import Path

old_model = (
    Path(resemblyzer.__file__).resolve().parent
    / "pretrained.pt"
)

new_model = Path("models/voice_encoder.pt")

new_model.parent.mkdir(
    parents=True,
    exist_ok=True
)

checkpoint = torch.load(
    old_model,
    map_location="cpu",
    weights_only=False
)

torch.save(
    {"model_state": checkpoint["model_state"]},
    new_model
)

# Verify the converted model
torch.load(
    new_model,
    map_location="cpu",
    weights_only=True
)

print("Voice model converted successfully!")