# JobShield

JobShield is a machine learning-powered application designed to detect fraudulent job postings using natural language processing techniques. It includes a Python backend for model training and prediction, as well as a browser extension for user interaction.

## Features
- Cleans and preprocesses job posting text
- Balances dataset to prevent bias
- Trains a Random Forest classifier using TF-IDF features
- Evaluates model performance
- Saves trained model for inference
- Chrome extension for easy access

## Project Structure
```
requirements.txt
api/
    app.py
model/
    preprocess.py
    train_model.py
    __pycache__/
dataset/
    fake_job_postings.csv
extension/
    content.js
    manifest.json
    popup.html
    popup.js
    style.css
```

## Setup Instructions

### 1. Install Dependencies
```
pip install -r requirements.txt
```

### 2. Download NLTK Stopwords
The model training script will automatically download stopwords if not present.

### 3. Train the Model
```
python model/train_model.py
```
This will train the model and save it as `model/model.pkl`.

### 4. Run the API
```
python api/app.py
```

### 5. Use the Chrome Extension
- Load the `extension/` folder as an unpacked extension in Chrome.
- Interact with the popup to check job postings.

## Notes
- The dataset used is `dataset/fake_job_postings.csv`.
- The model is balanced to avoid bias toward non-fraudulent jobs.

## Authors
- Vivek Goud Adula

## License
MIT License
