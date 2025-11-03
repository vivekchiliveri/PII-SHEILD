"""Handles GLiNER model operations for PII detection"""

import torch
from gliner import GLiNER
from typing import List, Dict
import warnings

warnings.filterwarnings('ignore')


class ModelHandler:
    def __init__(self):
        self.model = None
        self.is_loaded = False
        self.current_model_name = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    def load_model(self, model_name: str):
        """Load GLiNER model"""
        try:
            print(f"Loading model: {model_name}")
            print(f"Using device: {self.device}")
            
            self.model = GLiNER.from_pretrained(model_name)
            
            if self.device == "cuda":
                self.model = self.model.to(self.device)
            
            self.is_loaded = True
            self.current_model_name = model_name
            print("✓ Model loaded successfully")
            return True
        except Exception as e:
            self.is_loaded = False
            self.current_model_name = None
            print(f"✗ Error loading model: {e}")
            raise
    
    def detect_pii(self, text: str, labels: List[str], threshold: float = 0.3) -> List[Dict]:
        """Detect PII entities in text using GLiNER"""
        if not self.is_loaded:
            raise Exception("Model not loaded. Please load a model first.")
        
        if not labels:
            raise Exception("No entity types selected.")
        
        if not text or not text.strip():
            return []
        
        try:
            cleaned_labels = []
            for label in labels:
                clean_label = label.replace('_', ' ').strip()
                if clean_label and clean_label not in cleaned_labels:
                    cleaned_labels.append(clean_label)
            
            if not cleaned_labels:
                return []
            
            print(f"Detecting with {len(cleaned_labels)} entity types, threshold: {threshold}")
            
            entities = self.model.predict_entities(text, cleaned_labels, threshold=threshold)
            
            result = []
            for entity in entities:
                result.append({
                    'start': entity['start'],
                    'end': entity['end'],
                    'text': entity['text'],
                    'label': entity['label'],
                    'score': float(entity['score'])
                })
            
            print(f"✓ Found {len(result)} entities")
            return result
            
        except Exception as e:
            print(f"Error detecting PII: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def anonymize_text(self, text: str, entities: List[Dict]) -> str:
        """Replace PII with placeholders, handling overlapping entities"""
        if not entities:
            return text
        
        try:
            # First, remove overlapping entities (keep the first occurrence)
            sorted_entities = sorted(entities, key=lambda x: x['start'])
            
            non_overlapping = []
            for entity in sorted_entities:
                has_overlap = False
                for existing in non_overlapping:
                    # Check if there's any overlap
                    if not (entity['end'] <= existing['start'] or entity['start'] >= existing['end']):
                        has_overlap = True
                        break
                
                if not has_overlap:
                    non_overlapping.append(entity)
            
            # Now sort in REVERSE order (right to left) so indices stay valid
            non_overlapping = sorted(non_overlapping, key=lambda x: x['start'], reverse=True)
            
            # Track entity counts per type for numbering
            entity_counts = {}
            
            # Build a map of original positions to their counts
            # We need to process forward to get correct numbering
            forward_sorted = sorted(non_overlapping, key=lambda x: x['start'])
            position_to_count = {}
            
            for entity in forward_sorted:
                label = entity['label'].lower().replace(' ', '_')
                if label not in entity_counts:
                    entity_counts[label] = 0
                entity_counts[label] += 1
                position_to_count[entity['start']] = (label, entity_counts[label])
            
            # Now replace from right to left using the pre-calculated counts
            result = text
            for entity in non_overlapping:
                start = entity['start']
                end = entity['end']
                
                # Get the pre-calculated label and count
                label, count = position_to_count[start]
                placeholder = f"[{label.upper()}_{count}]"
                
                # Replace in the result string
                result = result[:start] + placeholder + result[end:]
            
            return result
            
        except Exception as e:
            print(f"Error in anonymize_text: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def get_entity_summary(self, entities: List[Dict]) -> Dict[str, int]:
        """Get summary of detected entities by type"""
        summary = {}
        for entity in entities:
            label = entity['label']
            summary[label] = summary.get(label, 0) + 1
        return summary