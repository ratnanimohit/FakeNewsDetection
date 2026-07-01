import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
import joblib
import os
import random
from backend.preprocessing import clean_text

def generate_synthetic_dataset(num_samples=1500):
    print(f"Generating synthetic dataset with {num_samples} records...")
    
    real_templates = [
        "The city council approved a new budget of ${amount} million for public schools.",
        "Scientists at the University of {place} have published a study on climate change effects.",
        "The stock market saw a {percent}% increase today following tech earnings reports.",
        "A new public park will open next month in downtown {place}, featuring a community garden.",
        "Local sports team won their match {score} against their rivals on Sunday.",
        "The President signed a new healthcare bill into law this morning.",
        "Global trade reached record highs in Q3 according to the latest economic data.",
        "A tech company announced the release of their new flagship device, expected in {month}.",
        "Researchers have discovered a new species of frog in the Amazon rainforest.",
        "The annual music festival in {place} drew over 50,000 attendees this weekend."
    ]
    
    fake_templates = [
        "Shocking: Aliens found living underneath the {place} airport, government covers it up!",
        "Eating 10 pounds of chocolate a day is proven to cure all diseases, doctor claims.",
        "Breaking: The Earth is actually flat, and NASA has been lying to us all along.",
        "Drink bleach to instantly lose 50 pounds, a new viral trend suggests.",
        "Celebrity caught transforming into a reptilian humanoid during live television broadcast.",
        "Time travel confirmed: A man from 2050 was arrested in {place} yesterday.",
        "Secret society controls the weather using giant lasers in space.",
        "Vaccines contain microscopic microchips used to track your thoughts.",
        "Dinosaurs never existed; fossils were planted by time travelers as a prank.",
        "The moon is a giant hologram projected by the government to hide a secret base."
    ]
    
    places = ["New York", "London", "Tokyo", "Berlin", "Paris", "Sydney", "Toronto"]
    months = ["January", "April", "July", "October"]
    
    data = []
    
    # Generate balanced dataset
    half = num_samples // 2
    for _ in range(half):
        template = random.choice(real_templates)
        text = template.format(
            amount=random.randint(10, 500), 
            place=random.choice(places), 
            percent=round(random.uniform(1.0, 5.0), 1),
            score=f"{random.randint(1,5)}-{random.randint(0,4)}",
            month=random.choice(months)
        )
        data.append({"text": text, "label": 0})
        
    for _ in range(half):
        template = random.choice(fake_templates)
        text = template.format(place=random.choice(places))
        data.append({"text": text, "label": 1})
        
    df = pd.DataFrame(data)
    
    # Shuffle
    df = df.sample(frac=1).reset_index(drop=True)
    
    # Inject dirty data to test cleaning
    print("Injecting missing values and duplicates to simulate real-world data...")
    # Add exact duplicates
    df = pd.concat([df, df.sample(n=100, replace=True)], ignore_index=True)
    
    # Add some NaN values
    for _ in range(20):
        idx = random.randint(0, len(df)-1)
        df.loc[idx, 'text'] = np.nan
        
    return df

def train_pipeline():
    print("Starting ML Pipeline Upgrade...")
    
    os.makedirs('models', exist_ok=True)
    os.makedirs('dataset', exist_ok=True)
    
    # 1. Dataset Generation and Cleaning
    df = generate_synthetic_dataset(1500)
    
    print(f"Dataset initial size: {len(df)}")
    
    # Handle missing values
    df.dropna(subset=['text'], inplace=True)
    print(f"Dataset after dropping NaNs: {len(df)}")
    
    # Remove duplicates
    df.drop_duplicates(subset=['text'], inplace=True)
    print(f"Dataset after dropping duplicates: {len(df)}")
    
    # Save dataset for reference
    df.to_csv('dataset/synthetic_data.csv', index=False)
    
    # 2. Advanced Preprocessing
    print("Preprocessing text (this may take a moment)...")
    df['cleaned_text'] = df['text'].apply(clean_text)
    
    # Drop rows that became empty after cleaning
    df = df[df['cleaned_text'].str.strip() != '']
    print(f"Final dataset size for training: {len(df)}")
    
    X = df['cleaned_text']
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # 3. Feature Engineering: Advanced TF-IDF
    print("Vectorizing text with Unigrams and Bigrams...")
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1,2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    # 4. Model Comparison
    models = {
        "Logistic Regression": LogisticRegression(random_state=42),
        "Multinomial Naive Bayes": MultinomialNB(),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
        # Wrap SVC to provide probabilities
        "Linear SVC": CalibratedClassifierCV(LinearSVC(random_state=42, dual='auto'))
    }
    
    best_f1 = 0
    best_model_name = ""
    best_model = None
    
    print("\n--- Model Evaluation ---")
    for name, model in models.items():
        model.fit(X_train_vec, y_train)
        y_pred = model.predict(X_test_vec)
        
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        print(f"{name}: Accuracy = {acc:.4f}, F1-Score = {f1:.4f}")
        
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model = model
            
    # 5. Final Evaluation Report
    print("\n===========================================")
    print(f"BEST MODEL SELECTED: {best_model_name}")
    print("===========================================")
    
    y_pred_best = best_model.predict(X_test_vec)
    
    print("Classification Report:")
    print(classification_report(y_test, y_pred_best, target_names=["Real News", "Fake News"]))
    
    print("Confusion Matrix:")
    cm = confusion_matrix(y_test, y_pred_best)
    print(f"Real News (TN: {cm[0][0]}, FP: {cm[0][1]})")
    print(f"Fake News (FN: {cm[1][0]}, TP: {cm[1][1]})")
    
    # Save artifacts
    print(f"\nSaving {best_model_name} as the final production model...")
    joblib.dump(best_model, 'models/fake_news_model.pkl')
    joblib.dump(vectorizer, 'models/tfidf_vectorizer.pkl')
    print("Training complete!")

if __name__ == "__main__":
    train_pipeline()
