#importing libraries
#data processing
import numpy as np
import pandas as pd
import pickle 

#modelling
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, ConfusionMatrixDisplay, classification_report
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from scipy.stats import randint
from sklearn.preprocessing import LabelEncoder

#tree visualization
from sklearn.tree import export_graphviz
#from IPython.display import  Image
import graphviz
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()
from sklearn.model_selection import train_test_split


# Importing the training data
dataset = pd.read_csv('C:/Users/Nur Izzati/Desktop/Journal FYP/DATASET/diabetes_prediction_dataset.csv')

# Preview the data
print("Dataset : ", dataset.head())

# Selecting the features I want to include in the model
selected_features = ['gender', 'age', 'hypertension', 'heart_disease', 'smoking_history', 'bmi', 'HbA1c_level', 'blood_glucose_level']

# Handle missing values in smoking_history
dataset['smoking_history'].fillna('missing', inplace=True)  # Replace NaN with 'missing'

# Perform label encoding on smoking_history
label_encoder = LabelEncoder()
dataset['smoking_history'] = label_encoder.fit_transform(dataset['smoking_history'])

# Convert categorical variables to numerical
dataset['gender'] = dataset['gender'].map({'Female': 0, 'Male': 1})

# Filter data for females only
female_data = dataset[dataset['gender'] == 0]

# Splitting the filtered dataset into features (X) and target (y)
X = female_data[selected_features]
y = female_data['diabetes']

# Splitting the dataset into training set and test set
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=1/3, random_state=0)

# Preview the data
print("X train : ", X_train.head())
print("Y train", y_test.head())

# Create and train the random forest model
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# Make prediction on the test set
y_pred = rf_model.predict(X_test)

# Evaluate the model
accuracy = accuracy_score(y_test, y_pred)
print(f"Accuracy: {accuracy}")

# Print classification report for more detailed evaluation
print("Classification Report: ")
print(classification_report(y_test, y_pred))

# Get feature importances features from the trained model
feature_importances = pd.DataFrame({'Feature': X.columns, 'Importance': rf_model.feature_importances_})
print(feature_importances.sort_values(by='Importance', ascending=False))

# Save the model to a file
with open('diabetesPredictionwithFeatures.pkl', 'wb') as file:
    pickle.dump(rf_model, file)