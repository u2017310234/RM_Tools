import numpy as np

def calculate_beta(asset_returns: list, market_returns: list) -> dict:
    """
    Calculates the beta coefficient of an asset relative to the market.
    Beta measures the systematic risk of an asset relative to the market.

    Args:
        asset_returns (list): A list of historical returns for the asset.
        market_returns (list): A list of historical returns for the market benchmark.
                               Must be the same length as asset_returns.

    Returns:
        dict: A dictionary containing beta, alpha, R-squared, and correlation.
              Returns error dict if inputs are invalid.
    """
    if not asset_returns or not market_returns:
        print("Error: Asset returns and market returns cannot be empty.")
        return {"error": "Empty input data"}
    
    if len(asset_returns) != len(market_returns):
        print(f"Error: Asset returns ({len(asset_returns)}) and market returns ({len(market_returns)}) must have the same length.")
        return {"error": "Mismatched data length"}
    
    if len(asset_returns) < 10:
        print("Warning: Fewer than 10 observations may lead to unreliable beta estimates.")
    
    # Convert to numpy arrays
    asset_array = np.array(asset_returns)
    market_array = np.array(market_returns)
    
    # Calculate covariance and variance
    covariance = np.cov(asset_array, market_array)[0, 1]
    market_variance = np.var(market_array, ddof=1)
    
    if market_variance == 0:
        print("Error: Market variance is zero, cannot calculate beta.")
        return {"error": "Zero market variance"}
    
    # Calculate beta
    beta = covariance / market_variance
    
    # Calculate alpha (using simple mean returns)
    mean_asset_return = np.mean(asset_array)
    mean_market_return = np.mean(market_array)
    alpha = mean_asset_return - (beta * mean_market_return)
    
    # Calculate R-squared and correlation
    correlation = np.corrcoef(asset_array, market_array)[0, 1]
    r_squared = correlation ** 2
    
    result = {
        "beta": beta,
        "alpha": alpha,
        "r_squared": r_squared,
        "correlation": correlation,
        "observations": len(asset_returns),
        "mean_asset_return": mean_asset_return,
        "mean_market_return": mean_market_return
    }
    
    print(f"✓ Calculated Beta: {beta:.4f}")
    print(f"  Alpha: {alpha:.4f}")
    print(f"  R-squared: {r_squared:.4f}")
    print(f"  Correlation: {correlation:.4f}")
    
    return result

if __name__ == "__main__":
    print("=== Beta Coefficient Calculation Tool ===\n")
    
    # Example 1: High beta stock (more volatile than market)
    print("--- Example 1: High Beta Stock ---")
    market_returns_sample = [0.01, -0.02, 0.015, -0.01, 0.02, 0.005, -0.015, 0.018, -0.008, 0.012,
                             0.008, -0.012, 0.014, -0.005, 0.010, 0.003, -0.010, 0.015, -0.007, 0.009]
    
    high_beta_stock = [0.015, -0.030, 0.022, -0.015, 0.030, 0.008, -0.022, 0.027, -0.012, 0.018,
                       0.012, -0.018, 0.021, -0.008, 0.015, 0.005, -0.015, 0.022, -0.010, 0.013]
    
    result1 = calculate_beta(high_beta_stock, market_returns_sample)
    if "error" not in result1:
        print(f"\nInterpretation: Beta = {result1['beta']:.2f}")
        if result1['beta'] > 1:
            print("  → This stock is more volatile than the market (amplifies market movements)")
        print(f"  R² = {result1['r_squared']:.2f} → {result1['r_squared']*100:.1f}% of variance explained by market\n")
    
    # Example 2: Low beta stock (defensive)
    print("\n--- Example 2: Low Beta Stock (Defensive) ---")
    low_beta_stock = [0.005, -0.010, 0.008, -0.005, 0.010, 0.003, -0.008, 0.009, -0.004, 0.006,
                      0.004, -0.006, 0.007, -0.003, 0.005, 0.002, -0.005, 0.008, -0.004, 0.005]
    
    result2 = calculate_beta(low_beta_stock, market_returns_sample)
    if "error" not in result2:
        print(f"\nInterpretation: Beta = {result2['beta']:.2f}")
        if result2['beta'] < 1:
            print("  → This stock is less volatile than the market (defensive)")
        print(f"  R² = {result2['r_squared']:.2f}\n")
    
    # Example 3: Negative beta (inverse relationship)
    print("\n--- Example 3: Negative Beta Asset ---")
    negative_beta_asset = [-0.008, 0.015, -0.010, 0.008, -0.015, -0.003, 0.012, -0.014, 0.006, -0.009,
                           -0.006, 0.010, -0.011, 0.004, -0.008, -0.002, 0.008, -0.012, 0.005, -0.007]
    
    result3 = calculate_beta(negative_beta_asset, market_returns_sample)
    if "error" not in result3:
        print(f"\nInterpretation: Beta = {result3['beta']:.2f}")
        if result3['beta'] < 0:
            print("  → This asset moves inversely to the market (hedge asset)")
        print(f"  Correlation = {result3['correlation']:.2f}\n")
    
    # Error cases
    print("\n--- Testing Error Cases ---")
    result_error1 = calculate_beta([0.01, 0.02], [0.01, 0.02, 0.03])
    result_error2 = calculate_beta([], [])
