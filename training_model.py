#importing libraries
import numpy as np
import pandas as pd
import pickle 
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, roc_curve, roc_auc_score
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from scipy.stats import randint
from sklearn.preprocessing import StandardScaler, LabelEncoder
import seaborn as sns
import matplotlib.pyplot as plt

# Load the dataset
dataset = pd.read_csv('C:/Users/Nur Izzati/Desktop/Journal FYP/DATASET/diabetes_prediction_dataset.csv')

#Check for missing values
missing_values = dataset.isnull().sum()
print("Missing Values:\n", missing_values)

#Check for duplicate rows
duplicate_rows = dataset[dataset.duplicated()]
print("Duplicate Rows:\n", duplicate_rows)

#Count the number of duplicate rows
num_duplicates = duplicate_rows.shape[0]
print(f"Number of Duplicate Rows: {num_duplicates}")

# Select features
selected_features = ['HbA1c_level', 'blood_glucose_level', 'bmi', 'age', 'hypertension']

#Convert categorical variables to numerical
dataset['gender'] = dataset['gender'].map({'Female': 0, 'Male': 1})

#filter data for females only
female_Data = dataset[dataset['gender'] == 0]

#splitting the filtered dataset into features (X) adn target (Y)
X = female_Data[selected_features]
y = female_Data['diabetes']

# Split the dataset
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=1/3, random_state=0)

#Data Preprocessing
#Feature Scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

#preview the data
print("X train : ",X_train.head())

#preview the data
print("Y train",y_test.head())

# Create and train the random forest model
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train_scaled, y_train)

# Perform hyperparameter tuning
param_dist = {
    'n_estimators': randint(10, 200),
    'max_depth': [None] + list(randint(2, 20).rvs(1)),
    'min_samples_split': randint(2, 20),
    'min_samples_leaf': randint(1, 20),
}

rf_random = RandomizedSearchCV(
    RandomForestClassifier(random_state=42),
    param_distributions=param_dist,
    n_iter=100,
    cv=3,
    verbose=1,
    n_jobs=-1,
    random_state=42
)

rf_random.fit(X_train_scaled, y_train)

# Get the best hyperparameters
best_params = rf_random.best_params_
print("Best Hyperparameters:", best_params)

# Create a new model using the best hyperparameters
rf_model_tuned = RandomForestClassifier(random_state=42, **best_params)
rf_model_tuned.fit(X_train_scaled, y_train)

# Make predictions on the test set with the tuned model
y_pred_tuned = rf_model_tuned.predict(X_test_scaled)

# Evaluate the tuned model
accuracy_tuned = accuracy_score(y_test, y_pred_tuned)
print(f"Tuned Model Accuracy: {accuracy_tuned}")

# Print classification report for more detailed evaluation
print("Classification Report for Tuned Model:")
print(classification_report(y_test, y_pred_tuned))

# Get feature importances features from the tuned model
feature_importances_tuned = pd.DataFrame({'Feature': X.columns, 'Importance': rf_model_tuned.feature_importances_})
print("Feature Importances for Tuned Model:")
print(feature_importances_tuned.sort_values(by='Importance', ascending=False))

#bar chart
#plotting feature importance
plt.figure(figsize=(10,6))
sns.barplot(x='Importance', y='Feature', data=feature_importances_tuned.sort_values(by='Importance', ascending=False))
plt.title('Feature Importance')
plt.xlabel('Importance')
plt.ylabel('Feature')

#save the plot as an image file
plt.savefig('feature_importances_bar.png', bbox_inches='tight')

plt.show()

#ROC curve
#calculate predicted probalities for ROC curve
y_probs = rf_model_tuned.predict_proba(X_test_scaled)[:,1]

#calculate ROC curve
fpr, tpr, thresholds = roc_curve(y_test, y_probs)

#plot ROC curve
plt.figure(figsize=(8,6))
plt.plot(fpr, tpr, color='blue', lw=2, label='ROC curve (AUC = {:.2f})'.format(roc_auc_score(y_test, y_probs)))
plt.plot([0,1], [0,1], color='red', lw=2, linestyle='--')
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('Receiver Operating Characteristic (ROC) Curve')
plt.legend(loc='lower right')
plt.tight_layout()
plt.savefig('roc_curve.png')  # Save the plot as an image file
plt.show()

# Compute the correlation matrix
corr_matrix = X.corr()

# Generate a mask for the upper triangle
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))

# Set up the matplotlib figure
plt.figure(figsize=(10, 8))

# Draw the heatmap with the mask and correct aspect ratio
sns.heatmap(corr_matrix, mask=mask, cmap='coolwarm', annot=True, fmt=".2f", linewidths=.5)

# Add title and display the plot
plt.title('Correlation Heatmap')
plt.savefig('correlation_heatmap.png', bbox_inches='tight') #save the plot as an image file
plt.show()

def load_scaler():
    with open('diabetesPredictionFeatures.pkl', 'rb') as file:
        scaler = pickle.load(file)
    return scaler

def load_rf_model():
    with open('diabetesPredictionFeatures.pkl', 'rb') as file:
        rf_model_tuned, _ = pickle.load(file)
    return rf_model_tuned

# Save the tuned model to a file
with open('diabetesPredictionFeatures.pkl', 'wb') as file:
    pickle.dump((rf_model_tuned, scaler), file)
