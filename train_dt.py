from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import pandas as pd

# Set the CSV file path
csv_path = "/home/cindy/Downloads/dataset_100k_batch.csv"  # Corrected path

def train_dt_model():
    print("Reading the dataset...")
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: File not found at {csv_path}")
        return

    # --- Step 1: Feature Processing ---
    print("Processing features...")
    le = LabelEncoder()
    
    # Convert text features (IP, MAC) to numeric values
    for col in ['src_ip', 'dst_ip', 'src_mac', 'dst_mac']:
        # Convert columns to strings to avoid errors, then encode as numbers
        df[f'{col}_enc'] = le.fit_transform(df[col].astype(str))

    # Select features for training
    # These features are critical for distinguishing traffic types
    features = [
        'protocol',        # Protocol (e.g., TCP/UDP)
        'src_port',        # Source port
        'dst_port',        # Destination port
        'src_ip_enc',      # Encoded source IP
        'dst_ip_enc',      # Encoded destination IP
        'src_mac_enc',     # Encoded source MAC
        'dst_mac_enc'      # Encoded destination MAC
    ]
    
    X = df[features]
    y = df['is_conflict']  # Target label: 0 = Normal, 1 = Conflict

    # --- Step 2: Split the Dataset ---
    # Split the dataset into 70% training and 30% testing
    print("Splitting the dataset (70% Train, 30% Test)...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

    # --- Step 3: Train the Model ---
    print("Training the Decision Tree model...")
    clf = DecisionTreeClassifier(random_state=42)
    clf.fit(X_train, y_train)

    # --- Step 4: Predict and Evaluate ---
    print("Evaluating the model...")
    y_pred = clf.predict(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    
    print("\n" + "="*30)
    print(f" Model Evaluation Results")
    print("="*30)
    print(f"Accuracy: {accuracy * 100:.2f}%")
    print("-" * 30)
    print("Detailed Report:")
    # Output Precision, Recall, F1-score
    print(classification_report(y_test, y_pred, target_names=['Normal', 'Conflict']))
    print("-" * 30)
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

if __name__ == "__main__":
    # Ensure scikit-learn and pandas are installed
    # pip install scikit-learn pandas
    train_dt_model()