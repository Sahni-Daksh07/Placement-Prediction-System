"""
CLI Script to train the Placement Prediction ML Model.
Usage: python train.py
"""
import os
from ml_training.train_model import train_and_export_model

if __name__ == '__main__':
    root_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_file = os.path.join(root_dir, 'ml_training', 'dataset.csv')
    model_file = os.path.join(root_dir, 'ml_training', 'placement_model.joblib')
    metadata_file = os.path.join(root_dir, 'ml_training', 'model_metadata.json')

    print("Starting ML Model Training Pipeline...")
    train_and_export_model(dataset_file, model_file, metadata_file)
    print("Model Training completed successfully!")
