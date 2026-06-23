import os
import csv
import datetime

class VaultXTaxExporter:
    def __init__(self, export_dir="exports"):
        self.export_dir = export_dir
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        print("[VaultX Tax] Initializing Tax Exporter...")

    def generate_report(self, year=None):
        if not year:
            year = datetime.datetime.now().year - 1
            
        print(f"[VaultX Tax] Querying database for realized taxable events in {year}...")
        
        # Simulating historical taxable events from the database
        events = [
            {"date": f"{year}-03-15", "type": "SELL", "asset": "ETH", "amount": 5.0, "price_usd": 3200.0, "gain_loss": 1500.0},
            {"date": f"{year}-06-20", "type": "TRADE", "asset": "BTC", "amount": 0.5, "price_usd": 65000.0, "gain_loss": -500.0},
            {"date": f"{year}-09-10", "type": "INCOME", "asset": "USDC", "amount": 1000.0, "price_usd": 1.0, "gain_loss": 1000.0},
        ]
        
        filepath = os.path.join(self.export_dir, f"VaultX_Tax_Report_{year}.csv")
        
        with open(filepath, 'w', newline='') as csvfile:
            fieldnames = ['date', 'type', 'asset', 'amount', 'price_usd', 'gain_loss']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for event in events:
                writer.writerow(event)
                
        print(f"\n✅ Success: Tax report generated at {filepath}")
        print("This file is formatted to be imported directly into TurboTax, CoinTracking, or given to your CPA.")
        return filepath

if __name__ == "__main__":
    exporter = VaultXTaxExporter()
    exporter.generate_report()
