import pandas as pd
import numpy as np
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from datetime import timedelta
import joblib
from flask import jsonify

# YOUR EXACT PATH
DATA_PATH = r"C:\Users\Nalluri\Downloads\archive"

class WaterPredictor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.imputer = SimpleImputer(strategy='mean')
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
        self.df = None
        self.saved_features = None
    
    def load_data(self):
        """Load data from YOUR path"""
        csv_files = [f for f in os.listdir(DATA_PATH) if f.endswith('.csv')]
        if not csv_files:
            raise FileNotFoundError(f"No CSV in {DATA_PATH}")
        
        file_path = os.path.join(DATA_PATH, csv_files[0])
        print(f"✅ Loading: {file_path}")
        
        self.df = pd.read_csv(file_path)
        if 'Date' in self.df.columns:
            self.df['Date'] = pd.to_datetime(self.df['Date'])
            self.df = self.df.sort_values('Date').reset_index(drop=True)
        
        print(f"✅ Data loaded: {self.df.shape}")
        print(f"✅ Columns: {list(self.df.columns)}")
        return self.df
    
    def train(self):
        """Train model - FIXED features error"""
        self.load_data()
        
        # Define features HERE - FIXED!
        possible_features = ['Water_Level_m', 'Temperature_C', 'Rainfall_mm', 'pH']
        target = 'Dissolved_Oxygen_mg_L'
        
        # Use only available features
        self.saved_features = [f for f in possible_features if f in self.df.columns]
        if len(self.saved_features) == 0:
            # Fallback to any numeric columns except Date
            numeric_cols = self.df.select_dtypes(include=[np.number]).columns
            self.saved_features = [col for col in numeric_cols if col != 'Date'][:3]
        
        if target in self.df.columns:
            y = self.df[target]
        else:
            y = self.df[self.saved_features[0]]  # Predict first feature
        
        print(f"✅ Features: {self.saved_features}")
        print(f"✅ Target: {y.name}")
        
        X = self.df[self.saved_features].fillna(0)
        
        # Scale and train
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        
        # Save EVERYTHING
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model, 'models/water_model.pkl')
        joblib.dump(self.scaler, 'models/scaler.pkl')
        joblib.dump(self.saved_features, 'models/features.pkl')
        joblib.dump(self.df.columns.tolist(), 'models/all_columns.pkl')
        self.is_trained = True
        
        print("✅ Model trained successfully!")
        return self
    
    def predict_do(self, water_level=2.5, temp=15.0, rainfall=50.0, ph=7.0):
        """Predict Dissolved Oxygen - FIXED"""
        if not self.is_trained:
            self.train()
        
        # Create input matching saved features
        input_dict = {
            'Water_Level_m': water_level,
            'Temperature_C': temp,
            'Rainfall_mm': rainfall,
            'pH': ph
        }
        
        input_data = []
        for feature in self.saved_features:
            input_data.append(input_dict.get(feature, 0.0))
        
        input_scaled = self.scaler.transform(np.array(input_data).reshape(1, -1))
        prediction = self.model.predict(input_scaled)[0]
        return float(prediction)
    
    def forecast_water_level(self, days=7):
        """Forecast - FIXED features reference"""
        if not self.is_trained:
            self.train()
        
        last_row = self.df.iloc[-1]
        predictions = []
        
        # FIXED: Use self.saved_features
        input_data = [last_row.get(f, 0) for f in self.saved_features]
        input_scaled = self.scaler.transform(np.array(input_data).reshape(1, -1))
        
        for _ in range(days):
            pred = self.model.predict(input_scaled)[0]
            predictions.append(float(pred))
            # Update first feature for next prediction
            input_data[0] = pred
            input_scaled = self.scaler.transform(np.array(input_data).reshape(1, -1))
        
        dates = [self.df['Date'].max() + timedelta(days=i+1) for i in range(days)]
        return {
            'dates': [d.strftime('%Y-%m-%d') for d in dates],
            'predictions': predictions,
            'recent_actual': float(self.df['Water_Level_m'].tail(1).values[0] if 'Water_Level_m' in self.df.columns else 0)
        }

# Global instance
predictor = None

def get_predictor():
    global predictor
    if predictor is None:
        predictor = WaterPredictor()
        predictor.train()
    return predictor

# Test function
def test():
    p = get_predictor()
    print("\n🔥 TEST RESULTS:")
    print("Prediction:", p.predict_do(2.5, 20, 100, 7.2))
    forecast = p.forecast_water_level(3)
    print("Forecast:", forecast)

if __name__ == "__main__":
    test()