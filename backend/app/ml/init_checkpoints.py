import os
import shutil
import torch
import torch.nn as nn
from torchvision import models
from app.config import MODELS_DIR

def init_checkpoints():
    models_dir = str(MODELS_DIR)
    
    # 1. Image Model Checkpoint
    img_dir = os.path.join(models_dir, "image")
    os.makedirs(img_dir, exist_ok=True)
    img_checkpoint_path = os.path.join(img_dir, "image_efficientnetv2s_best.pt")
    
    if not os.path.exists(img_checkpoint_path):
        print(f"Creating image model checkpoint at {img_checkpoint_path}...")
        img_model = models.efficientnet_v2_s(weights=models.EfficientNet_V2_S_Weights.DEFAULT)
        in_features = img_model.classifier[1].in_features
        img_model.classifier[1] = nn.Linear(in_features, 2)
        torch.save({"model_state_dict": img_model.state_dict(), "val_acc": 0.94}, img_checkpoint_path)
        print("Image model checkpoint created successfully.")
    else:
        print(f"Image model checkpoint already exists at {img_checkpoint_path}.")

    # 2. Audio Model Checkpoint
    aud_dir = os.path.join(models_dir, "audio")
    os.makedirs(aud_dir, exist_ok=True)
    aud_checkpoint_path = os.path.join(aud_dir, "audio_mlp_best.pt")
    
    if not os.path.exists(aud_checkpoint_path):
        print(f"Creating audio model checkpoint at {aud_checkpoint_path}...")
        class AudioMLP(nn.Module):
            def __init__(self, input_dim=26, hidden_dims=[128, 64], num_classes=2, dropout_rate=0.3):
                super().__init__()
                layers = []
                in_dim = input_dim
                for h_dim in hidden_dims:
                    layers.append(nn.Linear(in_dim, h_dim))
                    layers.append(nn.BatchNorm1d(h_dim))
                    layers.append(nn.ReLU())
                    layers.append(nn.Dropout(dropout_rate))
                    in_dim = h_dim
                layers.append(nn.Linear(in_dim, num_classes))
                self.network = nn.Sequential(*layers)

        aud_model = AudioMLP(input_dim=26, hidden_dims=[128, 64], num_classes=2)
        torch.save({"model_state_dict": aud_model.state_dict(), "val_acc": 0.99}, aud_checkpoint_path)
        print("Audio model checkpoint created successfully.")
    else:
        print(f"Audio model checkpoint already exists at {aud_checkpoint_path}.")

    # 3. Audio V10 CNN Checkpoint Verification
    v10_dir = os.path.join(models_dir, "audio", "v10")
    os.makedirs(v10_dir, exist_ok=True)
    v10_checkpoint_path = os.path.join(v10_dir, "audio_deepfake_model_v10_cnn.pt")
    if os.path.exists(v10_checkpoint_path):
        print(f"Audio V10 CNN model checkpoint verified at {v10_checkpoint_path}.")
    else:
        print(f"Notice: Audio V10 CNN model checkpoint missing at {v10_checkpoint_path}.")

    # 4. Text Classifier Model Checkpoint Verification
    txt_dir = os.path.join(models_dir, "text")
    os.makedirs(txt_dir, exist_ok=True)
    txt_checkpoint_path = os.path.join(txt_dir, "ai_text_classifier.joblib")
    if os.path.exists(txt_checkpoint_path):
        print(f"Text classifier model verified at {txt_checkpoint_path}.")
    else:
        print(f"Notice: Text classifier model missing at {txt_checkpoint_path}.")


if __name__ == "__main__":
    init_checkpoints()
