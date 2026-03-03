"""
Backtesting Engine for NEPSE IntelliTrade AI
Simulates historical signal performance and calculates key metrics.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from data.db_connector import db
import logging
import json

logger = logging.getLogger(__name__)


class Backtester:
    """Simulate historical trading performance based on signals"""
    
    def __init__(self, initial_capital: float = 1000000, commission_pct: float = 0.004):
        self.initial_capital = initial_capital  # NPR 10 Lakhs default
        self.commission_pct = commission_pct     # NEPSE broker commission ~0.4%
        self.risk_free_rate = 0.08               # ~8% FD rate in Nepal
    
    def get_historical_signals(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch historical signals from database"""
        query = """
            SELECT ts.symbol, ts.signal_date, ts.signal_type, ts.confidence, ts.risk_level
            FROM trading_signals ts
            WHERE ts.signal_date BETWEEN %s AND %s
            ORDER BY ts.signal_date, ts.symbol
        """
        results = db.execute_query(query, (start_date, end_date))
        return pd.DataFrame(results) if results else pd.DataFrame()
    
    def get_price_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch price data for a symbol"""
        query = """
            SELECT date, open, high, low, close, volume
            FROM market_data
            WHERE symbol = %s AND date BETWEEN %s AND %s
            ORDER BY date
        """
        results = db.execute_query(query, (symbol, start_date, end_date))
        return pd.DataFrame(results) if results else pd.DataFrame()
    
    def simulate_trade(self, signal: Dict, prices: pd.DataFrame, hold_days: int = 5) -> Optional[Dict]:
        """Simulate a single trade based on signal"""
        if prices.empty:
            return None
        
        signal_date = signal['signal_date']
        signal_type = signal['signal_type']
        
        # Find entry price (next day open after signal)
        prices['date'] = pd.to_datetime(prices['date'])
        future_prices = prices[prices['date'] > pd.to_datetime(signal_date)]
        
        if len(future_prices) < 2:
            return None
        
        entry_price = float(future_prices.iloc[0]['open'])
        entry_date = future_prices.iloc[0]['date']
        
        # Find exit price (after hold_days or last available)
        if len(future_prices) > hold_days:
            exit_price = float(future_prices.iloc[hold_days]['close'])
            exit_date = future_prices.iloc[hold_days]['date']
        else:
            exit_price = float(future_prices.iloc[-1]['close'])
            exit_date = future_prices.iloc[-1]['date']
        
        # Calculate return
        if signal_type in ['BUY', 'STRONG_BUY']:
            gross_return = (exit_price - entry_price) / entry_price
        elif signal_type in ['SELL', 'STRONG_SELL']:
            gross_return = (entry_price - exit_price) / entry_price  # Short profit
        else:
            return None  # Skip NEUTRAL signals
        
        # Apply commission (entry + exit)
        net_return = gross_return - (2 * self.commission_pct)
        
        return {
            'symbol': signal['symbol'],
            'signal_type': signal_type,
            'signal_date': signal_date,
            'entry_date': entry_date,
            'entry_price': entry_price,
            'exit_date': exit_date,
            'exit_price': exit_price,
            'gross_return': gross_return * 100,
            'net_return': net_return * 100,
            'win': net_return > 0
        }
    
    def run_backtest(self, start_date: str, end_date: str, hold_days: int = 5) -> Dict:
        """Run full backtest simulation"""
        logger.info(f"Starting backtest from {start_date} to {end_date}")
        
        signals = self.get_historical_signals(start_date, end_date)
        
        if signals.empty:
            logger.warning("No signals found in date range")
            return {'error': 'No signals found'}
        
        trades = []
        
        for _, signal in signals.iterrows():
            # Extend end_date for price lookup
            extended_end = (datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=hold_days + 5)).strftime("%Y-%m-%d")
            prices = self.get_price_data(signal['symbol'], start_date, extended_end)
            
            trade = self.simulate_trade(signal.to_dict(), prices, hold_days)
            if trade:
                trades.append(trade)
        
        if not trades:
            return {'error': 'No valid trades simulated'}
        
        trades_df = pd.DataFrame(trades)
        
        # Calculate metrics
        metrics = self._calculate_metrics(trades_df)
        
        return {
            'period': {'start': start_date, 'end': end_date},
            'total_trades': len(trades),
            'metrics': metrics,
            'trades': trades[:20]  # Return first 20 trades as sample
        }
    
    def _calculate_metrics(self, trades_df: pd.DataFrame) -> Dict:
        """Calculate performance metrics"""
        returns = trades_df['net_return'].values / 100  # Convert to decimal
        
        # Win Rate
        win_rate = trades_df['win'].sum() / len(trades_df) * 100
        
        # Average Return
        avg_return = np.mean(returns) * 100
        
        # Sharpe Ratio (annualized, assuming ~220 trading days)
        if np.std(returns) > 0:
            daily_rf = self.risk_free_rate / 220
            sharpe = (np.mean(returns) - daily_rf) / np.std(returns) * np.sqrt(220)
        else:
            sharpe = 0
        
        # Max Drawdown (cumulative)
        cumulative = np.cumsum(returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdowns = running_max - cumulative
        max_drawdown = np.max(drawdowns) * 100
        
        # Profit Factor
        gross_wins = trades_df[trades_df['net_return'] > 0]['net_return'].sum()
        gross_losses = abs(trades_df[trades_df['net_return'] < 0]['net_return'].sum())
        profit_factor = gross_wins / gross_losses if gross_losses > 0 else float('inf')
        
        # Average Win/Loss
        avg_win = trades_df[trades_df['win']]['net_return'].mean() if trades_df['win'].sum() > 0 else 0
        avg_loss = trades_df[~trades_df['win']]['net_return'].mean() if (~trades_df['win']).sum() > 0 else 0
        
        return {
            'win_rate': round(win_rate, 2),
            'avg_return_pct': round(avg_return, 2),
            'sharpe_ratio': round(sharpe, 2),
            'max_drawdown_pct': round(max_drawdown, 2),
            'profit_factor': round(profit_factor, 2),
            'avg_win_pct': round(avg_win, 2),
            'avg_loss_pct': round(avg_loss, 2),
            'total_return_pct': round(np.sum(returns) * 100, 2)
        }
    
    def generate_report(self, backtest_result: Dict) -> str:
        """Generate a human-readable backtest report"""
        if 'error' in backtest_result:
            return f"Backtest Error: {backtest_result['error']}"
        
        m = backtest_result['metrics']
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║           NEPSE IntelliTrade AI - Backtest Report            ║
╠══════════════════════════════════════════════════════════════╣
║ Period: {backtest_result['period']['start']} to {backtest_result['period']['end']}
║ Total Trades: {backtest_result['total_trades']}
╠══════════════════════════════════════════════════════════════╣
║ PERFORMANCE METRICS                                          ║
╠══════════════════════════════════════════════════════════════╣
║ Win Rate:        {m['win_rate']:.2f}%
║ Total Return:    {m['total_return_pct']:.2f}%
║ Avg Return/Trade: {m['avg_return_pct']:.2f}%
║ Sharpe Ratio:    {m['sharpe_ratio']:.2f}
║ Max Drawdown:    {m['max_drawdown_pct']:.2f}%
║ Profit Factor:   {m['profit_factor']:.2f}
║ Avg Win:         {m['avg_win_pct']:.2f}%
║ Avg Loss:        {m['avg_loss_pct']:.2f}%
╚══════════════════════════════════════════════════════════════╝
        """
        return report


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    backtester = Backtester()
    
    # Example: Backtest last 6 months
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d")
    
    result = backtester.run_backtest(start_date, end_date)
    print(backtester.generate_report(result))
