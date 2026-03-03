import numpy as np
import pandas as pd
from typing import Dict

class PriceRangeProjector:
    """Monte Carlo simulation for price range projection"""
    
    def __init__(self, simulations: int = 1000):
        self.simulations = simulations
    
    def project_price_range(self, historical_prices: pd.Series, horizons: list = [5, 10]) -> Dict:
        """
        Project probable price ranges using Monte Carlo simulation
        
        Args:
            historical_prices: Series of historical closing prices
            horizons: List of forecast horizons in days
        
        Returns:
            Dictionary with probable low/high for each horizon
        """
        if len(historical_prices) < 30:
            raise ValueError("Insufficient historical data (need at least 30 days)")
            
        # Ensure historical prices are float (avoids Decimal issues)
        historical_prices = historical_prices.astype(float)
        
        # Calculate daily returns
        returns = historical_prices.pct_change().dropna()
        
        # Get distribution parameters
        mean_return = returns.mean()
        std_return = returns.std()
        
        # Current price
        current_price = historical_prices.iloc[-1]
        
        results = {}
        
        for horizon in horizons:
            # Run Monte Carlo simulation
            simulated_prices = []
            
            for _ in range(self.simulations):
                # Generate random returns
                random_returns = np.random.normal(mean_return, std_return, horizon)
                
                # Calculate end price
                end_price = current_price * np.prod(1 + random_returns)
                simulated_prices.append(end_price)
            
            # Calculate probability ranges (25th and 75th percentiles)
            simulated_prices = np.array(simulated_prices)
            
            results[f"horizon_{horizon}d"] = {
                "probable_low": round(np.percentile(simulated_prices, 25), 2),
                "probable_high": round(np.percentile(simulated_prices, 75), 2),
                "mean": round(np.mean(simulated_prices), 2),
                "confidence": 75
            }
        
        return results
    
    def calculate_probability_distribution(self, historical_prices: pd.Series, horizon: int = 5) -> np.ndarray:
        """Calculate full probability distribution for charting"""
        returns = historical_prices.pct_change().dropna()
        mean_return = returns.mean()
        std_return = returns.std()
        current_price = historical_prices.iloc[-1]
        
        simulated_prices = []
        
        for _ in range(self.simulations):
            random_returns = np.random.normal(mean_return, std_return, horizon)
            end_price = current_price * np.prod(1 + random_returns)
            simulated_prices.append(end_price)
        
        return np.array(simulated_prices)
