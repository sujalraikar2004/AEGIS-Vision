"""
Accident Detection Model Definition and Loading
"""
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import timm


class AccidentDetectionModel(nn.Module):
    """Binary Classifier for Accident Detection"""
    
    def __init__(self, model_name='efficientnet_b0', pretrained=False):
        super(AccidentDetectionModel, self).__init__()
        
        # Load pretrained model
        self.backbone = timm.create_model(model_name, pretrained=pretrained, num_classes=0)
        
        # Get feature dimension
        num_features = self.backbone.num_features
        
        # Classification head
        self.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(num_features, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        features = self.backbone(x)
        output = self.classifier(features)
        return output


def load_model(model_path, device):
    """Load the trained accident detection model"""
    print(f"Loading model from: {model_path}")
    
    checkpoint = torch.load(model_path, map_location=device, weights_only=False)
    config = checkpoint['config']
    
    # Create and load model
    model = AccidentDetectionModel(model_name=config['model_name'], pretrained=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    model = model.to(device)
    model.eval()
    
    print(f"✓ Model loaded successfully")
    return model, config


def get_transforms(img_size=224):
    """Get image transforms for inference"""
    return transforms.Compose([
        transforms.Resize((img_size, img_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
