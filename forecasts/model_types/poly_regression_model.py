import pandas as pd
import numpy as np
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')


# ── 1. GROUP DATA BY INDICATION ──────────────────────────────────────────────

def group_by_indication(df):
    """
    Takes your merged dataset and returns a dictionary where each key is an
    indication and each value is a DataFrame of drugs with that indication.
    """
    indication_groups = {}
    
    for indication, group in df.groupby('Indication'):
        indication_groups[indication] = group.copy()
    
    print("Indications found in dataset:")
    for ind, grp in indication_groups.items():
        drugs = grp['Drug'].nunique()
        print(f"  {ind}: {drugs} drug(s)")
    
    return indication_groups


# ── 2. BUILD AVERAGE REVENUE TRAJECTORY FOR AN INDICATION ────────────────────

def build_indication_trajectory(indication_groups, indication):
    """
    For a given indication, calculates the average revenue trajectory across
    all drugs, indexed by years since launch (year 1, year 2 etc.) rather
    than calendar year, so drugs launched at different times are comparable.
    """
    if indication not in indication_groups:
        print(f"Indication '{indication}' not found. Available: {list(indication_groups.keys())}")
        return None
    
    group = indication_groups[indication]
    all_trajectories = []
    
    for drug, drug_data in group.groupby('Drug'):
        # Sort by year and reset to years-since-launch
        drug_data = drug_data.sort_values('year')
        drug_data = drug_data[drug_data['revenue_usd'].notna() & (drug_data['revenue_usd'] > 0)]
        
        if len(drug_data) == 0:
            continue
        
        # Index from year 1 (year since launch, not calendar year)
        drug_data = drug_data.copy()
        drug_data['year_since_launch'] = range(1, len(drug_data) + 1)
        drug_data['drug'] = drug
        
        all_trajectories.append(drug_data[['drug', 'year_since_launch', 'revenue_usd']])
    
    if not all_trajectories:
        print(f"No valid revenue data for indication: {indication}")
        return None
    
    combined = pd.concat(all_trajectories)
    
    # Average revenue at each year since launch across all drugs
    avg_trajectory = combined.groupby('year_since_launch')['revenue_usd'].agg(['mean', 'std', 'count'])
    avg_trajectory.columns = ['avg_revenue_usd', 'std_revenue_usd', 'drug_count']
    avg_trajectory = avg_trajectory.reset_index()
    
    print(f"\nAverage trajectory for '{indication}' based on {combined['drug'].nunique()} drug(s):")
    print(avg_trajectory.to_string(index=False))
    
    return avg_trajectory


# ── 3. FIT A REGRESSION MODEL TO THE TRAJECTORY ──────────────────────────────

def fit_trajectory_model(avg_trajectory, degree=3):
    """
    Fits a polynomial regression to the average revenue trajectory.
    Degree 3 captures the typical ramp-up, peak, and decline shape.
    """
    X = avg_trajectory[['year_since_launch']].values
    y = avg_trajectory['avg_revenue_usd'].values
    
    model = make_pipeline(PolynomialFeatures(degree), LinearRegression())
    model.fit(X, y)
    
    r_squared = model.score(X, y)
    print(f"\nModel fitted with polynomial degree {degree}. R² = {r_squared:.3f}")
    
    return model


# ── 4. PREDICT REVENUE WITH USER INPUTS ──────────────────────────────────────

def predict_revenue(indication, year_launched, known_revenues, indication_groups, forecast_years=10):
    """
    Main function the user calls. Takes:
      - indication: string e.g. 'Breast Cancer'
      - year_launched: int e.g. 2020
      - known_revenues: dict of {year_number: revenue} e.g. {1: 500, 2: 800}
      - indication_groups: output of group_by_indication()
      - forecast_years: how many years forward to predict (default 10)
    
    Returns a DataFrame with the predicted revenues by year.
    """
    
    # Step 1: Build average trajectory for the indication
    avg_trajectory = build_indication_trajectory(indication_groups, indication)
    if avg_trajectory is None:
        return None
    
    # Step 2: Fit model to the trajectory
    model = fit_trajectory_model(avg_trajectory)
    
    # Step 3: Calculate a scaling factor from known revenues
    # This anchors the prediction to the user's actual data
    if known_revenues:
        scaling_factors = []
        for yr_num, actual_rev in known_revenues.items():
            predicted_at_yr = model.predict([[yr_num]])[0]
            if predicted_at_yr > 0:
                scaling_factors.append(actual_rev / predicted_at_yr)
        
        # Use the average scaling factor to adjust the whole curve
        scaling_factor = np.mean(scaling_factors)
        print(f"\nScaling factor from known revenues: {scaling_factor:.3f}")
        print("(Values > 1 mean your drug is outperforming the indication average)")
    else:
        scaling_factor = 1.0
        print("\nNo known revenues provided — using unscaled indication average")
    
    # Step 4: Generate forecast
    # Start from year after last known revenue, go to forecast_years
    last_known_year = max(known_revenues.keys()) if known_revenues else 0
    forecast_year_numbers = list(range(1, forecast_years + 1))
    
    results = []
    for yr_num in forecast_year_numbers:
        calendar_year = year_launched + yr_num - 1
        predicted_raw = model.predict([[yr_num]])[0]
        predicted_scaled = max(predicted_raw * scaling_factor, 0)  # revenue can't be negative
        
        is_known = yr_num in known_revenues
        results.append({
            'year_since_launch': yr_num,
            'calendar_year': calendar_year,
            'predicted_revenue_usd': known_revenues.get(yr_num, predicted_scaled),
            'is_known_datapoint': is_known
        })
    
    forecast_df = pd.DataFrame(results)

    print("\nForecast generated:")
    
    # Step 5: Print and plot
    print(f"\n── 10-Year Revenue Forecast for {indication} drug (launched {year_launched}) ──")
    print(forecast_df.to_string(index=False))
    
    plot_forecast(forecast_df, indication, year_launched, known_revenues)
    

    return forecast_df


# ── 5. PLOT THE FORECAST ──────────────────────────────────────────────────────

def plot_forecast(forecast_df, indication, year_launched, known_revenues):
    """
    Plots the forecast, distinguishing known data points from predictions.
    """
    known = forecast_df[forecast_df['is_known_datapoint']]
    predicted = forecast_df[~forecast_df['is_known_datapoint']]
    
    plt.figure(figsize=(10, 6))
    
    # Plot predicted line
    plt.plot(forecast_df['calendar_year'], forecast_df['predicted_revenue_usd'],
             'b-', linewidth=2, label='Forecast')
    
    # Highlight known data points
    if len(known) > 0:
        plt.scatter(known['calendar_year'], known['predicted_revenue_usd'],
                    color='green', s=100, zorder=5, label='Known revenues (your inputs)')
    
    plt.xlabel('Year')
    plt.ylabel('Revenue (USD millions)')
    plt.title(f'10-Year Revenue Forecast\n{indication} | Launched {year_launched}')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()