import os
import json
import requests
import datetime

class VaultXAnalyst:
    def __init__(self, portfolio_db_path):
        self.portfolio_db_path = portfolio_db_path
        print("[VaultX Analyst] Initializing Neural Engine...")

    def fetch_current_holdings(self):
        """Simulates fetching from VaultX's database."""
        print(f"[VaultX Analyst] Connecting to {self.portfolio_db_path}...")
        return {
            "BTC": {"amount": 2.5, "value_usd": 150000},
            "ETH": {"amount": 35.0, "value_usd": 105000},
            "USDC": {"amount": 50000.0, "value_usd": 50000},
            "AAPL": {"amount": 100.0, "value_usd": 17000}
        }

    def analyze_portfolio(self):
        holdings = self.fetch_current_holdings()
        total_value = sum([asset["value_usd"] for asset in holdings.values()])
        
        print("\n--- VaultX AI Risk Assessment ---")
        print(f"Total Portfolio Value: ${total_value:,.2f}")
        
        btc_pct = (holdings["BTC"]["value_usd"] / total_value) * 100
        stable_pct = (holdings["USDC"]["value_usd"] / total_value) * 100
        
        print(f"BTC Dominance: {btc_pct:.1f}%")
        print(f"Stablecoin Reserve: {stable_pct:.1f}%\n")
        
        if btc_pct > 60:
            print("AI Recommendation: High concentration in Bitcoin. Consider taking profits into stablecoins to reduce volatility risk.")
        elif stable_pct > 40:
            print("AI Recommendation: Cash drag detected. High stablecoin allocation means you are losing out to inflation. Consider deploying into yield-bearing assets or DCA into blue-chips.")
        else:
            print("AI Recommendation: Portfolio looks well diversified across assets and risk profiles. Continue current strategy.")
            
        print("-----------------------------------")
        return True

if __name__ == "__main__":
    analyst = VaultXAnalyst(portfolio_db_path="vaultx_data.sqlite")
    analyst.analyze_portfolio()
