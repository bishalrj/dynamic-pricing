import pandas as pd
import numpy as np
import scipy.stats as stats
from scipy.stats import chi2_contingency
import matplotlib.pyplot as plt
import seaborn as sns

def simulate_ab_test_data(n_users: int = 20000, seed: int = 42) -> pd.DataFrame:
    """
    Simulates user sessions.
    Group A receives static pricing.
    Group B receives dynamic pricing.
    """
    np.random.seed(seed)
    
    # Users randomly assigned 50/50
    user_ids = range(1, n_users + 1)
    group = np.random.choice(['A', 'B'], size=n_users)
    
    # Pricing mechanics
    base_price = 15.0
    base_conversion = 0.60
    price_elasticity = 0.6  # Sensitivity to price increases
    
    data = []
    for g in group:
        # Dynamic pricing introduces random surges per session in this simulation
        local_surge = np.random.uniform(1.0, 2.5) if g == 'B' else 1.0
        offered_price = base_price * local_surge
        
        # 1. Conversion Rate
        if g == 'A':
            conv_prob = base_conversion
        else:
            # People are less likely to convert at higher prices
            conv_prob = base_conversion * np.exp(-price_elasticity * (local_surge - 1.0))
            
        converted = np.random.random() < conv_prob
        
        # 2. Ride Completion Rate
        # Higher prices often mean drivers are more incentivized to accept/complete rides
        base_completion = 0.75
        if converted:
            completion_prob = base_completion + (0.15 * (local_surge - 1.0) / 1.5) if g == 'B' else base_completion
            completion_prob = min(0.99, completion_prob)
            completed = int(np.random.random() < completion_prob)
            revenue = offered_price if completed else 0.0
        else:
            completed = 0
            revenue = 0.0
            
        data.append({
            'group': g,
            'offered_price': offered_price,
            'converted': int(converted),
            'completed': completed,
            'revenue': revenue
        })
        
    return pd.DataFrame(data)

def run_statistical_tests(df: pd.DataFrame):
    """
    Calculates t-tests for continuous targets (revenue) and
    Chi-Square tests for categorical targets (conversion).
    """
    group_a = df[df['group'] == 'A']
    group_b = df[df['group'] == 'B']
    
    n_A, n_B = len(group_a), len(group_b)
    
    # --- Metric definitions ---
    # 1. Conversion Rate
    conv_a = group_a['converted'].sum()
    conv_b = group_b['converted'].sum()
    cr_a, cr_b = conv_a / n_A, conv_b / n_B
    
    # 2. Revenue per User
    rev_a = group_a['revenue']
    rev_b = group_b['revenue']
    
    # --- Statistical Testing ---
    # Chi-Square Test for Conversion
    # H0: Conversion rates are equal across groups
    contingency = [[conv_a, n_A - conv_a], [conv_b, n_B - conv_b]]
    chi2, p_val_conv, dof, ex = chi2_contingency(contingency)
    
    # Welch's T-Test for Revenue per User
    # H0: Average revenues are equal across groups
    t_stat_rev, p_val_rev = stats.ttest_ind(rev_a, rev_b, equal_var=False)
    
    # Confidence Intervals (95%) for Revenue per user
    ci_a = stats.t.interval(0.95, df=n_A-1, loc=np.mean(rev_a), scale=stats.sem(rev_a))
    ci_b = stats.t.interval(0.95, df=n_B-1, loc=np.mean(rev_b), scale=stats.sem(rev_b))
    
    alpha = 0.05
    
    print("=" * 45)
    print("           A/B TESTING RESULTS")
    print("=" * 45)
    print(f"Group A (Static):  N = {n_A}")
    print(f"  Conversion:     {cr_a:.2%}")
    print(f"  Avg Revenue:    ${np.mean(rev_a):.2f}  95% CI: [{ci_a[0]:.2f}, {ci_a[1]:.2f}]")
    print("-" * 45)
    print(f"Group B (Dynamic): N = {n_B}")
    print(f"  Conversion:     {cr_b:.2%}")
    print(f"  Avg Revenue:    ${np.mean(rev_b):.2f}  95% CI: [{ci_b[0]:.2f}, {ci_b[1]:.2f}]")
    
    print("=" * 45)
    print("           STATISTICAL SIGNIFICANCE")
    print("=" * 45)
    
    # Reporting Chi-square
    print(f"[Conversion Rate] Chi-Square p-value: {p_val_conv:.4e}")
    if p_val_conv < alpha:
        print(f"-> SIGNIFICANT: Group {'A' if cr_a > cr_b else 'B'} has significantly better conversion.")
    else:
        print("-> NOT SIGNIFICANT: No statistical difference in conversions.")
        
    print("\n[Revenue per User] Welch's T-Test p-value: {:.4e}".format(p_val_rev))
    if p_val_rev < alpha:
        print(f"-> SIGNIFICANT: Group {'A' if np.mean(rev_a) > np.mean(rev_b) else 'B'} has significantly higher revenue.")
    else:
        print("-> NOT SIGNIFICANT: No statistical difference in average revenue.")

def generate_visualizations(df: pd.DataFrame):
    """
    Constructs distributions visually portraying the tradeoff dynamics.
    """
    plt.figure(figsize=(15, 6))
    
    # 1. Bar Plot comparing aggregate Conversion and Completion Rates
    plt.subplot(1, 2, 1)
    rates = df.groupby('group')[['converted', 'completed']].mean() * 100
    rates.plot(kind='bar', ax=plt.gca(), colormap='Set2')
    plt.title('Conversion and Completion Funnel by Group')
    plt.ylabel('Percentage (%)')
    plt.xticks(rotation=0)
    plt.ylim(0, 100)
    
    # 2. KDE Distribution of Revenue (showing shape of Dynamic surge curve vs Static point)
    plt.subplot(1, 2, 2)
    # Filter only converted users to see the pricing density clearly
    converted_mask = df[df['converted'] == 1]
    sns.kdeplot(data=converted_mask, x='revenue', hue='group', common_norm=False, fill=True, palette='Set2')
    plt.title('Revenue Distribution (Only Converted Users)')
    plt.xlabel('Revenue ($)')
    
    plt.tight_layout()
    plt.savefig("output/ab_testing_results.png")
    print("\n[INFO] Generated visualizations saved to 'output/ab_testing_results.png'")

if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    
    print("Simulating A/B Test Traces... (N=20,000)")
    ab_df = simulate_ab_test_data()
    
    run_statistical_tests(ab_df)
    generate_visualizations(ab_df)
