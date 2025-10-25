import torch
import torch.nn as nn
import torchvision.transforms as T
import cv2
import numpy as np
from pathlib import Path
from torchvision.models.video import r2plus1d_18

# ✅ Same architecture as training
class R2Plus1D_Finetune(nn.Module):
    def __init__(self, num_classes=2):
        super().__init__()
        self.model = r2plus1d_18(weights="KINETICS400_V1")
        in_features = self.model.fc.in_features
        self.model.fc = nn.Linear(in_features, num_classes)

    def forward(self, x):
        return self.model(x)

# ✅ Load model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model_path = Path(__file__).resolve().parent / "model" / "best_r2plus1d.pth"

model = R2Plus1D_Finetune(num_classes=2).to(device)
model.load_state_dict(torch.load(model_path, map_location=device))
model.eval()

# ✅ Transforms
transform = T.Compose([
    T.ToPILImage(),
    T.Resize((112, 112)),
    T.ToTensor(),
    T.Normalize(mean=[0.43216, 0.394666, 0.37645],
                std=[0.22803, 0.22145, 0.216989])
])

# ✅ Prediction
def predict_video(video_path):
    cap = cv2.VideoCapture(video_path)
    frames = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = transform(frame)
        frames.append(frame)

    cap.release()

    if len(frames) < 16:
        return "Error: not enough frames in video"

    # Uniform sampling
    num_frames = 16
    idx = np.linspace(0, len(frames) - 1, num_frames).astype(int)
    sampled = torch.stack([frames[i] for i in idx])  # [T, C, H, W]
    sampled = sampled.permute(1, 0, 2, 3)  # [C, T, H, W]
    sampled = sampled.unsqueeze(0).to(device)  # [1, 3, T, H, W]

    with torch.no_grad():
        preds = model(sampled)
        probs = torch.softmax(preds, dim=1)[0]
        pred_class = torch.argmax(probs).item()
        confidence = probs[pred_class].item() * 100

    label = "Shoplifter" if pred_class == 1 else "Non-Shoplifter"
    return f"{label} ({confidence:.2f}% confidence)"
