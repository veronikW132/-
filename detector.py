import torch
import torchvision
from torchvision import transforms as T
import cv2
import numpy as np

class GuestDetector:
    def __init__(self, confidence_threshold=0.5):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = self._load_model()
        self.confidence_threshold = confidence_threshold
        self.transform = T.Compose([T.ToTensor()])
        
    def _load_model(self):
        model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
        model.eval()
        return model.to(self.device)
    
    def predict(self, image_path):
        image = cv2.imread(image_path)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        img_tensor = self.transform(image_rgb).to(self.device)
        
        with torch.no_grad():
            predictions = self.model([img_tensor])
        
        pred = predictions[0]
        boxes = pred['boxes'].cpu().numpy()
        labels = pred['labels'].cpu().numpy()
        scores = pred['scores'].cpu().numpy()
        
        mask = (scores >= self.confidence_threshold) & (labels == 1)
        boxes = boxes[mask]
        scores = scores[mask]
        
        return boxes, scores
    
    def visualize(self, image_path, boxes, output_path):
        image = cv2.imread(image_path)
        for box in boxes:
            x1, y1, x2, y2 = map(int, box)
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 200, 0), 3)
            cv2.putText(image, 'Guest', (x1, y1-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 0), 2)
        cv2.imwrite(output_path, image)
        return len(boxes)