import cv2
import numpy as np
from django.conf import settings
import os
from ..models import Deteccao, ImagemTreinamento


class FVLService:
    def __init__(self):
        self.model_path = os.path.join(settings.BASE_DIR, 'fvl_model')
        os.makedirs(self.model_path, exist_ok=True)
    
    def extract_features(self, image):
        """Extract features from image using histogram and color features"""
        # Convert to different color spaces
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        
        # Calculate histograms
        hist_hsv = cv2.calcHist([hsv], [0, 1, 2], None, [50, 50, 50], [0, 180, 0, 256, 0, 256])
        hist_hsv = cv2.normalize(hist_hsv, hist_hsv).flatten()
        
        hist_lab = cv2.calcHist([lab], [0, 1, 2], None, [50, 50, 50], [0, 256, 0, 256, 0, 256])
        hist_lab = cv2.normalize(hist_lab, hist_lab).flatten()
        
        # Combine features
        features = np.concatenate([hist_hsv, hist_lab])
        return features
    
    def train_from_database(self):
        """Train the model using images from the database"""
        features_dict = {}
        
        # Get all detections with images
        deteccoes = Deteccao.objects.all()
        
        for deteccao in deteccoes:
            imagens = deteccao.imagens.all()
            key = f"{deteccao.tipo_fvl}_{deteccao.qualidade}_{deteccao.tamanho}"
            
            if key not in features_dict:
                features_dict[key] = {
                    'tipo_fvl': deteccao.tipo_fvl,
                    'qualidade': deteccao.qualidade,
                    'tamanho': deteccao.tamanho,
                    'features': []
                }
            
            for imagem in imagens:
                try:
                    img_path = imagem.imagem.path
                    if os.path.exists(img_path):
                        img = cv2.imread(img_path)
                        if img is not None:
                            img = cv2.resize(img, (224, 224))
                            features = self.extract_features(img)
                            features_dict[key]['features'].append(features)
                except Exception as e:
                    print(f"Error processing image {imagem.id}: {e}")
        
        # Save features to file
        np.save(os.path.join(self.model_path, 'features.npy'), features_dict)
        return len(features_dict)
    
    def classify(self, image):
        """Classify an image using trained features"""
        features_path = os.path.join(self.model_path, 'features.npy')
        
        if not os.path.exists(features_path):
            return None, 0.0
        
        features_dict = np.load(features_path, allow_pickle=True).item()
        
        if not features_dict:
            return None, 0.0
        
        # Extract features from input image
        img = cv2.resize(image, (224, 224))
        input_features = self.extract_features(img)
        
        best_match = None
        best_confidence = 0.0
        
        # Compare with all trained features
        for key, data in features_dict.items():
            if not data['features']:
                continue
            
            # Calculate average similarity
            similarities = []
            for trained_features in data['features']:
                similarity = cv2.compareHist(
                    input_features.astype(np.float32),
                    trained_features.astype(np.float32),
                    cv2.HISTCMP_CORREL
                )
                similarities.append(similarity)
            
            avg_similarity = np.mean(similarities)
            
            if avg_similarity > best_confidence:
                best_confidence = avg_similarity
                best_match = {
                    'tipo_fvl': data['tipo_fvl'],
                    'qualidade': data['qualidade'],
                    'tamanho': data['tamanho']
                }
        
        if best_match and best_confidence > 0.5:
            return best_match, best_confidence
        
        return None, 0.0
    
    def add_training_image(self, deteccao_id, image):
        """Add a new training image for a detection"""
        try:
            deteccao = Deteccao.objects.get(id=deteccao_id)
            
            # Save image
            filename = f"training_{deteccao_id}_{len(deteccao.imagens.all())}.jpg"
            img_path = os.path.join(settings.MEDIA_ROOT, 'treinamento', filename)
            os.makedirs(os.path.dirname(img_path), exist_ok=True)
            cv2.imwrite(img_path, image)
            
            # Create ImagemTreinamento record
            imagem = ImagemTreinamento.objects.create(
                deteccao=deteccao,
                imagem=f"treinamento/{filename}"
            )
            
            # Retrain model
            self.train_from_database()
            
            return imagem
        except Exception as e:
            print(f"Error adding training image: {e}")
            return None
