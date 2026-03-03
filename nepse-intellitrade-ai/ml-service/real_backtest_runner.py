import logging
import pandas as pd
from datetime import datetime, timedelta
from signal_generator import SignalGenerator
from backtester import Backtester
from data.db_connector import db

# Configure logging
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("RealBacktest")

def run_historical_simulation(symbols, days=180, capital=500000, start_date=None, end_date=None):
    print(f"\n{'='*80}")
    print(f"{'REAL SYSTEM BACKTEST (Consensus Engine)':^80}")
    print(f"{'='*80}")
    
    if start_date is None:
        start_date = datetime.now() - timedelta(days=days)
    if end_date is None:
        end_date = datetime.now()
        
    print(f"Goal: Prove Precision in Bull/Bear Cycles")
    print(f"Period: {start_date.date()} to {end_date.date()}")
    print(f"Initial Capital: Rs {capital:,.0f} per stock")
    print(f"{'-'*80}")
    
    gen = SignalGenerator()
    
    # Generate date range
    date_range = [start_date + timedelta(days=x) for x in range((end_date-start_date).days + 1)]
    
    results = []
    
    for symbol in symbols:
        try:
            print(f"Simulating {symbol}...", end="\r")
            
            # 1. Clear existing signals for clean slate
            db.execute_query("DELETE FROM trading_signals WHERE symbol = %s", (symbol,))
            
            # 2. Re-generate signals day by day (Time Travel)
            # This is significantly slower but proves the logic works without lookahead bias
            signal_count = 0
            for current_date in date_range:
                # print(f"Processing {current_date.date()}...", end="\r")
                sig = gen.calculate_signal(symbol, target_date=current_date.date())
                if sig:
                    gen.save_signal(sig)
                    signal_count += 1
            
            # 3. Run Backtester on these generated signals
            tester = Backtester(initial_capital=capital)
            res = tester.run_backtest(symbol, days=days)
            
            if res:
                results.append(res)
                print(f"OK {symbol}: {res['return_pct']:+.2f}% ({res['trades']} trades) [Signals Generated: {signal_count}]")
            else:
                print(f"NO DATA {symbol}: No Data Generated")
                
        except Exception as e:
            print(f"ERROR {symbol}: Error - {str(e)}")

    # 4. Summary Table
    output = []
    output.append(f"\n{'-'*80}")
    output.append(f"{'SYMBOL':<10} | {'RETURN %':<12} | {'P&L (Rs)':<15} | {'TRADES':<10} | {'FINAL VALUE'}")
    output.append(f"{'-'*80}")
    
    total_initial = 0
    total_final = 0
    
    results.sort(key=lambda x: x['return_pct'], reverse=True)
    
    for r in results:
        pnl = r['final_value'] - r['initial_capital']
        total_initial += r['initial_capital']
        total_final += r['final_value']
        
        output.append(f"{r['symbol']:<10} | {r['return_pct']:>+9.2f}%  | {pnl:>+12,.0f}   | {r['trades']:<10} | {r['final_value']:,.0f}")

    output.append(f"{'='*80}")
    total_return = ((total_final / total_initial) - 1) * 100 if total_initial > 0 else 0
    total_pnl = total_final - total_initial
    output.append(f"{'PORTFOLIO':<10} | {total_return:>+9.2f}%  | {total_pnl:>+12,.0f}   | {'ALL':<10} | {total_final:,.0f}")
    output.append(f"{'='*80}\n")
    
    final_output = "\n".join(output)
    print(final_output)
    
    with open("real_backtest_results.txt", "w", encoding="utf-8") as f:
        f.write(final_output)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=str, help='Start Date (YYYY-MM-DD)')
    parser.add_argument('--end', type=str, help='End Date (YYYY-MM-DD)')
    args = parser.parse_args()

    # diverse list of stocks including Sector Leaders (Finance/Hydro) and Laggards (Banks)
    symbols = ['CFCL', 'RLFL', 'NGPL', 'NICA']
    
    start_dt = datetime.strptime(args.start, '%Y-%m-%d') if args.start else datetime.now() - timedelta(days=180)
    end_dt = datetime.strptime(args.end, '%Y-%m-%d') if args.end else datetime.now()
    
    # Calculate days 
    days = (end_dt - start_dt).days
    
    # We need to hack run_historical_simulation to accept dates, 
    # but for now let's just modify the function call inside if we can't change signature easily.
    # Actually, let's update run_historical_simulation signature.
    
    run_historical_simulation(symbols, start_date=start_dt, end_date=end_dt)
