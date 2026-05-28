from django.core.management.base import BaseCommand
from deteccao.services.yolo_service import YoloService
from deteccao.services.camera_service import CameraService
from deteccao.services.fvl_service import FVLService
import cv2



class Command(BaseCommand):
    
    def handle(self, *args, **kwargs):
        
        camera = CameraService()
        yolo = YoloService()
        fvl = FVLService()
        
        while True:
            
            frame = camera.get_frame()
            
            if frame is None:
                continue
            
            detectou = yolo.deteccao(frame)
            
            for deteccao in detectou:
                x1, y1, x2, y2 = map(int, deteccao['bbox'])
                
                # Extract the detected object region for FVL classification
                object_region = frame[y1:y2, x1:x2]
                
                # Try to classify with FVL model
                fvl_result, fvl_confidence = fvl.classify(object_region)
                
                if fvl_result:
                    label = f"{fvl_result['tipo_fvl']} - {fvl_result['qualidade']} - {fvl_result['tamanho']} ({fvl_confidence:.2f})"
                    color = (0, 255, 0)  # Green for FVL match
                else:
                    label = f"Classe: {deteccao['classe']}"
                    color = (0, 0, 255)  # Red for YOLO only
                
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            cv2.imshow('Detection', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        camera.release()
        cv2.destroyAllWindows()