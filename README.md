# Fake News Detection System

A lightweight full-stack application to predict whether a given news article is Fake or Real using a Machine Learning model.

## Features
- **FastAPI Backend:** Fast and scalable backend serving predictions.
- **Scikit-learn Model:** Uses a trained Logistic Regression model with TF-IDF vectorization.
- **MongoDB History:** Stores prediction history.
- **Modern UI:** Clean, responsive, and dynamic user interface using Vanilla HTML/CSS/JS.

## Setup Instructions

### 1. Prerequisites
- Python 3.9+
- MongoDB installed and running locally on default port (27017).

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Train the Model
We provide a small dummy dataset to get started quickly. Run the training script to generate the model files.
```bash
python train.py
```

### 4. Start the Application
Run the FastAPI backend server (which also serves the frontend):
```bash
uvicorn backend.main:app --reload
```

### 5. Use the App
Open your browser and navigate to: http://localhost:8000/
