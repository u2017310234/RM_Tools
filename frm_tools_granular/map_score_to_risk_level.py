
DEFAULT_RISK_LEVEL_THRESHOLDS = {
    "Low": (0, 5),      # Score > 0 and <= 5
    "Medium": (5, 15),  # Score > 5 and <= 15
    "High": (15, 25),   # Score > 15 and <= 25
    "Critical": (25, float('inf')) # Score > 25
}

def map_score_to_level(score: float, thresholds: dict = None) -> str:
    """
    Maps a numerical risk score to a qualitative risk level based on defined thresholds.

    Args:
        score (float): The numerical risk score.
        thresholds (dict, optional): A dictionary defining the score ranges for each risk level.
                                     Keys are level names (str), values are tuples (min_exclusive, max_inclusive).
                                     Defaults to DEFAULT_RISK_LEVEL_THRESHOLDS.

    Returns:
        str: The qualitative risk level (e.g., "Low", "Medium", "High", "Critical") or "Undefined".
    """
    if thresholds is None:
        thresholds = DEFAULT_RISK_LEVEL_THRESHOLDS
    
    if score < 0:
        print("Warning: Risk score is negative, cannot map to a level.")
        return "Undefined"

    for level, (min_exclusive, max_inclusive) in thresholds.items():
        if min_exclusive < score <= max_inclusive:
            print(f"✓ Mapped score {score:.2f} to risk level: {level}")
            return level
            
    print(f"Warning: Score {score:.2f} did not fall into any defined threshold. Returning 'Undefined'.")
    return "Undefined"

if __name__ == "__main__":
    print("=== Risk Score to Level Mapping Tool ===\n")
    
    print("Default Thresholds:")
    for level, (min_val, max_val) in DEFAULT_RISK_LEVEL_THRESHOLDS.items():
        if max_val == float('inf'):
            print(f"  {level}: > {min_val}")
        else:
            print(f"  {level}: {min_val} < score ≤ {max_val}")
    
    print("\n--- Mapping Risk Scores to Levels ---")
    
    # Test various scores
    test_scores = [0.5, 3, 5, 7, 10, 15, 20, 25, 30, 100]
    
    for score in test_scores:
        level = map_score_to_level(score)
        print(f"Score {score:6.2f} → {level}")
    
    print("\n--- Testing Edge Cases ---")
    
    # Edge case: score exactly on boundary
    level_boundary = map_score_to_level(5.0)
    print(f"Boundary case (5.0): {level_boundary}")
    
    # Edge case: negative score
    level_negative = map_score_to_level(-5)
    print(f"Negative score (-5): {level_negative}")
    
    # Edge case: zero score
    level_zero = map_score_to_level(0)
    print(f"Zero score (0): {level_zero}")
    
    print("\n--- Using Custom Thresholds ---")
    custom_thresholds = {
        "Negligible": (0, 3),
        "Minor": (3, 8),
        "Moderate": (8, 15),
        "Significant": (15, 25),
        "Severe": (25, float('inf'))
    }
    
    print("\nCustom Thresholds:")
    for level, (min_val, max_val) in custom_thresholds.items():
        if max_val == float('inf'):
            print(f"  {level}: > {min_val}")
        else:
            print(f"  {level}: {min_val} < score ≤ {max_val}")
    
    print("\nMapping with custom thresholds:")
    test_scores_custom = [2, 5, 10, 20, 30]
    for score in test_scores_custom:
        level_custom = map_score_to_level(score, custom_thresholds)
        print(f"Score {score:4.1f} → {level_custom}")
