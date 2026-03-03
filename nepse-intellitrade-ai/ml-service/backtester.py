import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from data.db_connector import db
from signal_generator import SignalGenerator
from data.data_processor import DataProcessor
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Backtester:
    def __init__(self, initial_capital=100000):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.portfolio = {} # symbol: {quantity, entry_price}
        self.signal_gen = SignalGenerator()
        self.history = []

    def run_backtest(self, symbol: str, days=180):
        logger.info(f"Starting backtest for {symbol} over last {days} days...")
        
        # 1. Fetch historical data
        market_data = DataProcessor.get_market_data(symbol, days + 50) # Extra for indicators
        if market_data.empty:
            logger.error(f"No data for {symbol}")
            return
        
        market_data = market_data.sort_values('date')
        dates = market_data['date'].unique()
        
        # Start after some time to allow indicators to warm up
        test_dates = dates[30:]
        
        for i, current_date in enumerate(test_dates):
            # Mock the "current" state of data up to this date
            # In a real backtest, we'd need to ensure the SignalGenerator only sees past data
            # For simplicity, we'll use the SignalGenerator's current logic but we'd need to feed it 
            # data only up to current_date.
            
            # This is a simplified "light" backtest that uses the calculated technical indicators 
            # already in the DB. A high-fidelity backtest would recalculate indicators for each day.
            
            # Let's search for the signal for this date
            # Match signal for this specific date
            query = """
                SELECT signal_type, confidence, stop_loss, target_1
                FROM trading_signals
                WHERE symbol = %s AND signal_date = %s
            """
            signal = db.execute_query(query, (symbol, current_date.strftime('%Y-%m-%d')))
            
            day_data = market_data[market_data['date'] == current_date].iloc[0]
            price = day_data['close']
            high = day_data['high']
            low = day_data['low']
            
            # CHECK EXITS FIRST (Stop Loss / Target)
            if symbol in self.portfolio:
                pos = self.portfolio[symbol]
                
                # Check Stop Loss
                if pos.get('stop_loss') and low <= pos['stop_loss']:
                    # Trigger Stop Loss Sell
                    exit_price = pos['stop_loss'] 
                    # Slippage simulation: if gap down, use open
                    if day_data['open'] < exit_price: exit_price = day_data['open']
                    
                    qty = pos['quantity']
                    revenue = qty * exit_price
                    self.capital += revenue
                    
                    loss = (exit_price - pos['entry_price']) * qty
                    self.history.append({'date': current_date, 'action': 'STOP_LOSS', 'price': exit_price, 'qty': qty, 'capital': self.capital, 'pnl': loss})
                    logger.info(f"[{current_date.date()}] STOP LOSS {symbol} @ {exit_price:.2f} (Loss: {loss:.2f})")
                    del self.portfolio[symbol]
                    continue # Position closed, skip to next

                # Check Profit Target
                if pos.get('target') and high >= pos['target']:
                    # Trigger Target Sell
                    exit_price = pos['target']
                     # Slippage: if gap up, use open
                    if day_data['open'] > exit_price: exit_price = day_data['open']
                    
                    qty = pos['quantity']
                    revenue = qty * exit_price
                    self.capital += revenue
                    
                    profit = (exit_price - pos['entry_price']) * qty
                    self.history.append({'date': current_date, 'action': 'TAKE_PROFIT', 'price': exit_price, 'qty': qty, 'capital': self.capital, 'pnl': profit})
                    logger.info(f"[{current_date.date()}] TARGET HIT {symbol} @ {exit_price:.2f} (Profit: {profit:.2f})")
                    del self.portfolio[symbol]
                    continue

            if signal:
                sig = signal[0]
                sig_type = sig['signal_type']
                confidence = float(sig['confidence'])
                sl = float(sig['stop_loss']) if sig['stop_loss'] else None
                tp = float(sig['target_1']) if sig['target_1'] else None
                
                # Dynamic position sizing (Consensus Engine)
                # Use the strict Kelly recommendation from the SignalGenerator
                if sig.get('recommended_position_pct') is not None:
                     pos_pct = float(sig['recommended_position_pct'])
                else:
                    # Fallback legacy logic
                    if confidence >= 80:
                        pos_pct = 20.0 
                    elif confidence >= 60:
                        pos_pct = 10.0
                    else:
                        pos_pct = 0.0
                
                if 'BUY' in sig_type and symbol not in self.portfolio and pos_pct > 0:
                    # Buy
                    allocation = self.capital * (pos_pct / 100)
                    qty = int(allocation / price)
                    if qty > 0:
                        cost = qty * price
                        self.capital -= cost
                        self.portfolio[symbol] = {
                            'quantity': qty, 
                            'entry_price': price, 
                            'buy_date': current_date,
                            'stop_loss': sl,
                            'target': tp
                        }
                        self.history.append({'date': current_date, 'action': 'BUY', 'price': price, 'qty': qty, 'capital': self.capital})
                        logger.info(f"[{current_date.date()}] BUY {symbol} @ {price:.2f} (SL: {sl}, TP: {tp})")
                
                elif 'SELL' in sig_type and symbol in self.portfolio:
                    # Sell Signal (Manual Exit)
                    qty = self.portfolio[symbol]['quantity']
                    revenue = qty * price
                    self.capital += revenue
                    profit = (price - self.portfolio[symbol]['entry_price']) * qty
                    self.history.append({'date': current_date, 'action': 'SELL', 'price': price, 'qty': qty, 'capital': self.capital, 'pnl': profit})
                    logger.info(f"[{current_date.date()}] SELL {symbol} @ {price:.2f} (P&L: {profit:.2f})")
                    del self.portfolio[symbol]

        # Final portfolio valuation
        final_value = self.capital
        for sym, data in self.portfolio.items():
            last_price = market_data['close'].iloc[-1]
            final_value += data['quantity'] * last_price
            
        return {
            'symbol': symbol,
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'return_pct': ((final_value / self.initial_capital) - 1) * 100,
            'trades': len(self.history)
        }

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Run backtest for a specific symbol')
    parser.add_argument('--symbol', type=str, required=True, help='Stock symbol to backtest (e.g., NICA)')
    parser.add_argument('--days', type=int, default=180, help='Number of days to backtest (default: 180)')
    parser.add_argument('--capital', type=int, default=100000, help='Initial capital (default: 100000)')
    
    args = parser.parse_args()
    
    tester = Backtester(initial_capital=args.capital)
    res = tester.run_backtest(args.symbol, days=args.days)
    
    if res:
        print("\n" + "="*50)
        print(f"BACKTEST RESULTS: {args.symbol}")
        print("="*50)
        print(f"Initial Capital : Rs {res['initial_capital']:,.2f}")
        print(f"Final Value     : Rs {res['final_value']:,.2f}")
        print(f"Return          : {res['return_pct']:.2f}%")
        print(f"Total Trades    : {res['trades']}")
        print("="*50 + "\n")
