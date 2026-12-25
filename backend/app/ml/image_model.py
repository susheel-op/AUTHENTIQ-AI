import os
import traceback
from pathlib import Path

import torch
import torch.nn as nn
import timm
from torchvision import transforms
from PIL import Image

from app.core.logging import logger
from app.config import resolve_model_path


class ImageModelService:
    def __init__(self, model_path: str, device: str = "cpu"):
        self.device = torch.device(device)
        self.model = None
        self.is_loaded = False

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        # Prefer the newly trained EfficientNetV2-B0 model
        new_model_path = (
            Path(__file__).resolve().parent
            / "models"
            / "best_efficientnetv2_v2.pth"
        )

        if new_model_path.exists():
            resolved = str(new_model_path)
        else:
            resolved = resolve_model_path(model_path)

        self._load_model(resolved)

    def _load_model(self, model_path: str):
        if not model_path or not os.path.exists(model_path):
            logger.warning(f"Image model file not found at: {model_path}")
            self.is_loaded = False
            return

        try:
            logger.info(
                f"Loading EfficientNetV2-B0 weights from {model_path} "
                f"onto {self.device}"
            )

            checkpoint = torch.load(
                model_path,
                map_location=self.device
            )

            if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]
            elif isinstance(checkpoint, dict) and "state_dict" in checkpoint:
                state_dict = checkpoint["state_dict"]
            else:
                state_dict = checkpoint

            # Create the SAME architecture used during training
            model = timm.create_model(
                "tf_efficientnetv2_b0",
                pretrained=False,
                num_classes=2
            )

            # Load trained weights
            model.load_state_dict(state_dict, strict=True)

            model.to(self.device)
            model.eval()

            self.model = model
            self.is_loaded = True

            logger.info(
                "Image model (EfficientNetV2-B0) loaded successfully."
            )

        except Exception as e:
            logger.error(
                f"Failed to load image model: {e}\n"
                f"{traceback.format_exc()}"
            )
            self.is_loaded = False

    @torch.no_grad()
    def predict(self, image_input: Image.Image | torch.Tensor) -> float:
        """
        Returns probability of content being AI-generated
        (0.0 to 1.0).

        Training class mapping:
            ai   = 0
            real = 1
        """

        if not self.is_loaded or self.model is None:
            raise RuntimeError("Image model is not loaded.")

        if isinstance(image_input, Image.Image):
            if image_input.mode != "RGB":
                image_input = image_input.convert("RGB")

            tensor = (
                self.transform(image_input)
                .unsqueeze(0)
                .to(self.device)
            )
        else:
            tensor = image_input.to(self.device)

        logits = self.model(tensor)
        probs = torch.softmax(logits, dim=1)

        # Class 0 = AI, Class 1 = Real
        ai_prob = probs[0, 0].item()

        return ai_prob