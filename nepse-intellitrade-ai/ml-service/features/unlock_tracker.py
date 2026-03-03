"""
Unlock Tracker for NEPSE IntelliTrade AI
Tracks promoter share unlock dates and generates alerts.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from data.db_connector import db
import logging

logger = logging.getLogger(__name__)


class UnlockTracker:
    """
    Track promoter share unlock dates and generate risk alerts.
    When promoter shares unlock, there's often selling pressure.
    """
    
    def __init__(self):
        self.alert_days = [7, 30, 60]  # Days before unlock to alert
    
    def get_upcoming_unlocks(self, days_ahead: int = 90) -> List[Dict]:
        """Get all symbols with upcoming unlock dates"""
        query = """
            SELECT f.symbol, c.name, f.unlocking_date, f.promoter_shares, f.public_shares,
                   DATEDIFF(f.unlocking_date, CURDATE()) as days_until_unlock
            FROM fundamentals f
            JOIN company_info c ON f.symbol = c.symbol
            WHERE f.unlocking_date IS NOT NULL
              AND f.unlocking_date > CURDATE()
              AND f.unlocking_date <= DATE_ADD(CURDATE(), INTERVAL %s DAY)
            ORDER BY f.unlocking_date
        """
        results = db.execute_query(query, (days_ahead,))
        
        if not results:
            return []
        
        unlocks = []
        for row in results:
            # Calculate potential supply increase
            promoter = int(row['promoter_shares'] or 0)
            public = int(row['public_shares'] or 0)
            
            supply_increase = (promoter / public * 100) if public > 0 else 0
            
            # Risk level based on supply increase
            if supply_increase > 50:
                risk = "HIGH"
            elif supply_increase > 20:
                risk = "MEDIUM"
            else:
                risk = "LOW"
            
            unlocks.append({
                'symbol': row['symbol'],
                'name': row['name'],
                'unlock_date': row['unlocking_date'],
                'days_until': row['days_until_unlock'],
                'promoter_shares': promoter,
                'public_shares': public,
                'supply_increase_pct': round(supply_increase, 2),
                'risk_level': risk
            })
        
        return unlocks
    
    def get_unlock_alerts(self) -> List[Dict]:
        """Generate alerts for imminent unlocks"""
        alerts = []
        
        for days in self.alert_days:
            unlocks = self.get_upcoming_unlocks(days_ahead=days + 1)
            
            for unlock in unlocks:
                if unlock['days_until'] <= days:
                    alert_type = "CRITICAL" if days <= 7 else ("WARNING" if days <= 30 else "INFO")
                    
                    alerts.append({
                        'symbol': unlock['symbol'],
                        'alert_type': alert_type,
                        'message': f"Promoter shares unlock in {unlock['days_until']} days. "
                                   f"Potential {unlock['supply_increase_pct']}% supply increase.",
                        'unlock_date': unlock['unlock_date'],
                        'risk_level': unlock['risk_level']
                    })
        
        # Deduplicate by symbol (keep most urgent)
        seen = set()
        unique_alerts = []
        for alert in sorted(alerts, key=lambda x: 0 if x['alert_type'] == 'CRITICAL' else (1 if x['alert_type'] == 'WARNING' else 2)):
            if alert['symbol'] not in seen:
                unique_alerts.append(alert)
                seen.add(alert['symbol'])
        
        return unique_alerts
    
    def get_unlock_risk_score(self, symbol: str) -> float:
        """
        Get a risk score for a symbol based on unlock proximity.
        Higher score = higher risk from upcoming unlock.
        """
        query = """
            SELECT f.unlocking_date, f.promoter_shares, f.public_shares
            FROM fundamentals f
            WHERE f.symbol = %s AND f.unlocking_date IS NOT NULL
        """
        result = db.execute_query(query, (symbol,))
        
        if not result or not result[0]['unlocking_date']:
            return 0.0  # No unlock risk
        
        row = result[0]
        unlock_date = row['unlocking_date']
        today = datetime.now().date()
        
        if isinstance(unlock_date, str):
            unlock_date = datetime.strptime(unlock_date, "%Y-%m-%d").date()
        
        if unlock_date <= today:
            return 0.0  # Already unlocked
        
        days_until = (unlock_date - today).days
        
        # Risk increases as unlock approaches
        if days_until <= 7:
            time_factor = 1.0
        elif days_until <= 30:
            time_factor = 0.7
        elif days_until <= 60:
            time_factor = 0.4
        elif days_until <= 90:
            time_factor = 0.2
        else:
            return 0.0  # Too far away
        
        # Supply factor
        promoter = int(row['promoter_shares'] or 0)
        public = int(row['public_shares'] or 0)
        supply_increase = (promoter / public) if public > 0 else 0
        supply_factor = min(1.0, supply_increase / 0.5)  # Cap at 50% supply increase
        
        return round(time_factor * supply_factor * 100, 2)
    
    def integrate_with_signals(self, symbol: str, signal_score: float) -> float:
        """
        Adjust signal score based on unlock risk.
        Reduces bullish signals if unlock is approaching.
        """
        unlock_risk = self.get_unlock_risk_score(symbol)
        
        if signal_score > 0:  # Bullish signal
            # Reduce by unlock risk percentage
            adjusted = signal_score * (1 - unlock_risk / 100)
        else:
            # Bearish signals become stronger near unlock
            adjusted = signal_score * (1 + unlock_risk / 200)
        
        return adjusted


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    tracker = UnlockTracker()
    
    print("=== Upcoming Unlocks (90 days) ===")
    unlocks = tracker.get_upcoming_unlocks()
    
    for u in unlocks:
        print(f"{u['symbol']}: {u['days_until']} days ({u['risk_level']} risk)")
    
    print("\n=== Alerts ===")
    alerts = tracker.get_unlock_alerts()
    for a in alerts:
        print(f"[{a['alert_type']}] {a['symbol']}: {a['message']}")
