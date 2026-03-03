import optuna
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from models.ensemble_model import EnsembleModel
from data.db_connector import db
import json
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelTuner:
    def __init__(self, symbols=None):
        self.ensemble = EnsembleModel()
        self.symbols = symbols
        self.X = None
        self.y = None
        self.y_encoded = None
        self.label_encoder = LabelEncoder()

    def load_data(self):
        if self.symbols is None:
            query = """
                SELECT DISTINCT ti.symbol 
                FROM technical_indicators ti
                JOIN company_info ci ON ti.symbol = ci.symbol
                WHERE ci.sector NOT IN ('Mutual Fund', 'Promoter')
            """
            self.symbols = [row['symbol'] for row in db.execute_query(query)]
        
        logger.info(f"Loading data for {len(self.symbols)} symbols...")
        self.X, y = self.ensemble.prepare_training_data(self.symbols, lookback_days=365)
        self.y_encoded = self.label_encoder.fit_transform(y)
        self.y = y
        logger.info(f"Data loaded: {len(self.X)} samples")

    def objective_xgb(self, trial):
        param = {
            'n_estimators': trial.suggest_int('n_estimators', 50, 500),
            'max_depth': trial.suggest_int('max_depth', 3, 15),
            'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
            'subsample': trial.suggest_float('subsample', 0.5, 1.0),
            'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
            'gamma': trial.suggest_float('gamma', 1e-8, 1.0, log=True),
            'random_state': 42,
            'use_label_encoder': False,
            'eval_metric': 'mlogloss'
        }
        
        X_train, X_test, y_train, y_test = train_test_split(self.X, self.y_encoded, test_size=0.2, random_state=42)
        
        model = XGBClassifier(**param)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        accuracy = accuracy_score(y_test, preds)
        return accuracy

    def objective_rf(self, trial):
        param = {
            'n_estimators': trial.suggest_int('n_estimators', 50, 500),
            'max_depth': trial.suggest_int('max_depth', 5, 30),
            'min_samples_split': trial.suggest_int('min_samples_split', 2, 20),
            'min_samples_leaf': trial.suggest_int('min_samples_leaf', 1, 10),
            'max_features': trial.suggest_categorical('max_features', ['sqrt', 'log2', None]),
            'random_state': 42
        }
        
        X_train, X_test, y_train, y_test = train_test_split(self.X, self.y_encoded, test_size=0.2, random_state=42)
        
        model = RandomForestClassifier(**param)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        accuracy = accuracy_score(y_test, preds)
        return accuracy

    def tune_xgboost(self, n_trials=50):
        logger.info("Tuning XGBoost...")
        study = optuna.create_study(direction='maximize')
        study.optimize(self.objective_xgb, n_trials=n_trials)
        logger.info(f"Best XGBoost Params: {study.best_params}")
        return study.best_params

    def tune_rf(self, n_trials=50):
        logger.info("Tuning Random Forest...")
        study = optuna.create_study(direction='maximize')
        study.optimize(self.objective_rf, n_trials=n_trials)
        logger.info(f"Best RF Params: {study.best_params}")
        return study.best_params

    def save_best_params(self, xgb_params, rf_params):
        params = {
            'xgboost': xgb_params,
            'random_forest': rf_params
        }
        path = os.path.join('models', 'tuned_params.json')
        os.makedirs('models', exist_ok=True)
        with open(path, 'w') as f:
            json.dump(params, f, indent=4)
        logger.info(f"Saved tuned params to {path}")

def run_tuning():
    tuner = ModelTuner()
    tuner.load_data()
    
    xgb_params = tuner.tune_xgboost(n_trials=30)
    rf_params = tuner.tune_rf(n_trials=30)
    
    tuner.save_best_params(xgb_params, rf_params)

if __name__ == "__main__":
    run_tuning()
