import numpy as np

# Example portfolio structure:
# { "asset_id": {"value": 100000, "beta_to_market": 1.2, "sector": "Tech", "country": "USA"}, ... }
# Example stress scenarios:
# { "scenario_name": "Market Crash", 
#   "shocks": {"market_return": -0.20, "Tech_sector_additional_shock": -0.10, "USD_depreciation": 0.05} }

def apply_stress_scenario_to_portfolio(portfolio_holdings: dict, scenario: dict) -> tuple[float, dict]:
    """
    Applies a defined stress scenario to a portfolio and calculates the P&L impact.
    This is a simplified model. Real stress tests are much more complex.

    Args:
        portfolio_holdings (dict): A dictionary representing the portfolio.
                                   Keys are asset_ids, values are dicts with asset details
                                   (e.g., "value", "beta_to_market", "sector").
        scenario (dict): A dictionary defining the stress scenario, including "scenario_name"
                         and "shocks" (a dict of risk factor shocks, e.g., "market_return": -0.1).

    Returns:
        tuple[float, dict]: A tuple containing:
                            - total_pnl (float): The total profit or loss under the scenario.
                            - asset_pnls (dict): A dictionary with P&L for each asset.
                           Returns (float('nan'), {}) if inputs are invalid.
    """
    if not portfolio_holdings or not scenario or "shocks" not in scenario:
        print("Error: Invalid portfolio or scenario input.")
        return float('nan'), {}

    total_pnl = 0.0
    asset_pnls = {}
    
    shocks = scenario.get("shocks", {})
    market_shock = shocks.get("market_return", 0.0) # Default to no market shock if not specified

    print(f"\n--- Applying Stress Scenario: {scenario.get('scenario_name', 'Unnamed Scenario')} ---")

    for asset_id, details in portfolio_holdings.items():
        asset_value = details.get("value", 0)
        asset_pnl = 0

        # 1. Market-driven shock (if beta is available)
        beta = details.get("beta_to_market")
        if beta is not None:
            market_pnl = asset_value * beta * market_shock
            asset_pnl += market_pnl

        # 2. Sector-specific shock (example)
        asset_sector = details.get("sector")
        if asset_sector:
            sector_shock_key = f"{asset_sector}_sector_additional_shock" # e.g., "Tech_sector_additional_shock"
            sector_shock = shocks.get(sector_shock_key, 0.0)
            if sector_shock != 0.0:
                sector_pnl = asset_value * sector_shock
                asset_pnl += sector_pnl
        
        # 3. Currency shock (example - very simplified)
        #    Assumes asset value is in local currency and we are looking at impact from a base currency perspective.
        #    If asset is in USD and scenario has USD_depreciation, its value decreases from perspective of another currency.
        asset_currency = details.get("currency", "USD") # Assume USD if not specified
        currency_shock_key = f"{asset_currency}_depreciation" # e.g., "USD_depreciation"
        currency_shock_val = shocks.get(currency_shock_key, 0.0) # e.g., 0.05 means USD depreciates by 5%
        if currency_shock_val != 0.0:
             # If currency depreciates, value of asset in that currency decreases when viewed from another currency.
             # This is a simplification; actual FX impact depends on asset's currency and reporting currency.
            currency_pnl = asset_value * (-currency_shock_val) # Depreciation means loss of value
            asset_pnl += currency_pnl

        # Add other specific shocks as needed (e.g., interest rate, commodity price)
        
        asset_pnls[asset_id] = asset_pnl
        total_pnl += asset_pnl
        print(f"  Asset {asset_id}: Value={asset_value:,.2f}, Calculated P&L under scenario = {asset_pnl:,.2f}")

    print(f"--- Scenario End: {scenario.get('scenario_name', 'Unnamed Scenario')} ---")
    print(f"Total Portfolio P&L under scenario: {total_pnl:,.2f}")
    return total_pnl, asset_pnls

if __name__ == "__main__":
    print("=== Portfolio Stress Testing Tool ===\n")
    
    sample_portfolio = {
        "AssetA_TechStock": {"value": 100000, "beta_to_market": 1.2, "sector": "Tech", "currency": "USD"},
        "AssetB_Bond": {"value": 200000, "beta_to_market": 0.3, "sector": "Finance", "currency": "USD"}, # Simplified beta for bond
        "AssetC_RealEstate": {"value": 150000, "sector": "RealEstate", "currency": "EUR"} # No market beta specified
    }

    print("Portfolio Holdings:")
    for asset_id, details in sample_portfolio.items():
        print(f"  {asset_id}: ${details['value']:,}")
    print(f"  Total Portfolio Value: ${sum(d['value'] for d in sample_portfolio.values()):,}\n")

    # Scenario 1: Global Market Crash
    scenario1_market_crash = {
        "scenario_name": "Global Market Crash 20%",
        "shocks": {
            "market_return": -0.20, # 20% market drop
            "Tech_sector_additional_shock": -0.10, # Tech sector hit harder
            "USD_depreciation": 0.05 # USD weakens by 5%
        }
    }

    total_pnl1, asset_pnls1 = apply_stress_scenario_to_portfolio(sample_portfolio, scenario1_market_crash)
    if not np.isnan(total_pnl1):
        print(f"\n📊 Summary for '{scenario1_market_crash['scenario_name']}':")
        print(f"  Total Portfolio P&L: ${total_pnl1:,.2f}")
        print(f"  Portfolio Impact: {(total_pnl1 / sum(d['value'] for d in sample_portfolio.values()) * 100):.2f}%")

    # Scenario 2: Interest Rate Hike
    scenario2_interest_rate_hike = {
        "scenario_name": "Aggressive Interest Rate Hike",
        "shocks": {
            "market_return": -0.05, # General market dip
            "Finance_sector_additional_shock": -0.08, # Finance sector affected more
        }
    }

    total_pnl2, asset_pnls2 = apply_stress_scenario_to_portfolio(sample_portfolio, scenario2_interest_rate_hike)
    if not np.isnan(total_pnl2):
        print(f"\n📊 Summary for '{scenario2_interest_rate_hike['scenario_name']}':")
        print(f"  Total Portfolio P&L: ${total_pnl2:,.2f}")
        print(f"  Portfolio Impact: {(total_pnl2 / sum(d['value'] for d in sample_portfolio.values()) * 100):.2f}%")

    # Scenario 3: Commodity Shock (no direct impact expected)
    scenario3_commodity_shock = {
        "scenario_name": "Oil Price Spike 30%",
        "shocks": {
            "oil_price_change_percentage": 0.30 # 30% increase in oil price
            # No assets in sample_portfolio are directly sensitive to "oil_price_change_percentage"
            # in the current simple model.
        }
    }
    
    total_pnl3, asset_pnls3 = apply_stress_scenario_to_portfolio(sample_portfolio, scenario3_commodity_shock)
    if not np.isnan(total_pnl3):
         print(f"\n📊 Summary for '{scenario3_commodity_shock['scenario_name']}':")
         print(f"  Total Portfolio P&L: ${total_pnl3:,.2f} (Expected to be $0 as no direct linkage in model)")
         print(f"  Portfolio Impact: {(total_pnl3 / sum(d['value'] for d in sample_portfolio.values()) * 100):.2f}%")
