from ultralytics import YOLO


class YoloService:
    
    def __init__(self):
        self.model = YOLO("yolov8n.pt")
    
    def deteccao(self, frame):
        resultados = self.model(frame)
        deteccoes = []
        
        for result in resultados:
            for box in result.boxes:
                
                classes  = int(box.cls[0])
                confianca = float(box.conf[0])
                bbox = box.xyxy[0].tolist()
                
                deteccoes.append({
                    "classe": classes,
                    "confianca": confianca,
                    "bbox": bbox
                })
        return deteccoes
        
        