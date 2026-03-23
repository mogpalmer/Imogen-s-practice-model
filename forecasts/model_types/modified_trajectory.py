import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

FORECAST_END_YEAR = 2036


# ── 1. GROUP DATA BY INDICATION ───────────────────────────────────────────────

def group_by_indication(df):
    indication_groups = {}
    for indication, group in df.groupby('Indication_Group'):
        indication_groups[indication] = group.copy()

    print("Indication groups found in dataset:")
    for ind, grp in indication_groups.items():
        drugs = grp['Drug'].nunique()
        print(f"  {ind}: {drugs} drug(s)")

    return indication_groups


# ── 2. BUILD AVERAGE TRAJECTORY ───────────────────────────────────────────────

def build_indication_trajectory(indication_groups, indication):
    """
    Builds the average revenue trajectory for an indication group,
    indexed by years since launch so drugs from different eras are comparable.
    """
    if indication not in indication_groups:
        print(f"Indication '{indication}' not found.")
        print(f"Available: {list(indication_groups.keys())}")
        return None

    group = indication_groups[indication]
    all_trajectories = []

    for drug, drug_data in group.groupby('Drug'):
        drug_data = drug_data.sort_values('year')
        drug_data = drug_data[
            drug_data['revenue_usd'].notna() & (drug_data['revenue_usd'] > 0)
        ].copy()

        if len(drug_data) < 2:
            continue

        drug_data['year_since_launch'] = range(1, len(drug_data) + 1)
        drug_data['drug'] = drug
        all_trajectories.append(drug_data[['drug', 'year_since_launch', 'revenue_usd']])

    if not all_trajectories:
        print(f"No valid revenue data found for: {indication}")
        return None

    combined = pd.concat(all_trajectories)

    avg_trajectory = (
        combined
        .groupby('year_since_launch')['revenue_usd']
        .agg(['mean', 'std', 'count'])
        .rename(columns={'mean': 'avg_revenue_usd', 'std': 'std_revenue_usd', 'count': 'drug_count'})
        .reset_index()
    )

    print(f"\nTrajectory for '{indication}' built from {combined['drug'].nunique()} drug(s).")
    return avg_trajectory


# ── 3. COMPUTE YEAR-ON-YEAR GROWTH RATES FROM TRAJECTORY ─────────────────────

def compute_indication_growth_rates(avg_trajectory, max_years):
    """
    Converts the average trajectory into year-on-year percentage growth rates.
    These rates are what get applied forward from the last known revenue point,
    so the forecast follows the indication's pattern of growth/decline without
    forcing the absolute shape of the average onto your drug.

    If the trajectory data runs out before max_years, the final rate is held
    constant — this represents the long-run steady state for that indication.
    """
    revenues = avg_trajectory['avg_revenue_usd'].values
    years    = avg_trajectory['year_since_launch'].values.astype(int)

    growth_rates = {}
    for i in range(1, len(revenues)):
        if revenues[i - 1] > 0:
            rate = (revenues[i] - revenues[i - 1]) / revenues[i - 1]
            growth_rates[years[i - 1]] = rate

    # Extend to max_years using the last known rate
    if growth_rates:
        last_year = max(growth_rates.keys())
        last_rate = growth_rates[last_year]
    else:
        last_year = 1
        last_rate = 0.0

    for yr in range(last_year + 1, max_years + 1):
        growth_rates[yr] = last_rate

    print(f"\nGrowth rates derived from indication trajectory:")
    for yr, rate in sorted(growth_rates.items()):
        print(f"  Year {yr} → Year {yr+1}: {rate*100:+.1f}%")

    return growth_rates


# ── 4. MAIN PREDICTION FUNCTION ───────────────────────────────────────────────

def predict_revenue(indication, launch_year, known_revenues, indication_groups,
                    forecast_end_year=FORECAST_END_YEAR):
    """
    Predicts revenue from launch year to forecast_end_year (default 2036).

    Args:
        indication:        string — must match a key in indication_groups
        launch_year:       int    — calendar year the drug launched (user input)
        known_revenues:    dict   — {year_number: revenue_usd_millions}
                                    e.g. {1: 450, 2: 820, 3: 1100}
                                    consecutive from year 1, treated as ground truth
        indication_groups: dict   — output of group_by_indication()
        forecast_end_year: int    — last year of forecast (default 2036)

    Returns:
        DataFrame with one row per year from launch to forecast_end_year
    """

    total_years = forecast_end_year - launch_year + 1

    if total_years <= 0:
        raise ValueError(f"launch_year ({launch_year}) must be before forecast_end_year ({forecast_end_year})")

    print(f"\n{'='*60}")
    print(f"  Indication : {indication}")
    print(f"  Launch year: {launch_year}")
    print(f"  Forecast   : {launch_year} → {forecast_end_year} ({total_years} years)")
    print(f"  Known data : {known_revenues}")
    print(f"{'='*60}")

    # Step 1: Build average trajectory for the indication
    avg_trajectory = build_indication_trajectory(indication_groups, indication)
    if avg_trajectory is None:
        return None

    # Step 2: Extract year-on-year growth rates from the indication trajectory
    growth_rates = compute_indication_growth_rates(avg_trajectory, total_years)

    # Step 3: Establish the starting point for extrapolation
    if known_revenues:
        last_known_year    = max(known_revenues.keys())
        last_known_revenue = known_revenues[last_known_year]
    else:
        # No known revenues: use the indication average year 1 as the starting point
        last_known_year    = 0
        last_known_revenue = avg_trajectory['avg_revenue_usd'].iloc[0]
        print("\nNo known revenues provided — using indication average year 1 as starting point.")

    # Step 4: Build the forecast year by year
    # For known years: use actual values exactly (ground truth)
    # For unknown years: apply indication growth rates forward from the last known point
    results = []

    for yr_num in range(1, total_years + 1):
        calendar_year = launch_year + yr_num - 1

        if yr_num in known_revenues:
            # Ground truth — use exactly as provided
            revenue  = known_revenues[yr_num]
            is_known = True

        else:
            # Extrapolate forward from the last known revenue using indication growth rates
            # Each year compounds from the previous year's forecast
            years_beyond = yr_num - last_known_year
            revenue = last_known_revenue

            for step in range(years_beyond):
                rate_lookup_year = last_known_year + step
                # Use the last available rate if we've gone beyond the trajectory data
                rate = growth_rates.get(
                    rate_lookup_year,
                    growth_rates[max(growth_rates.keys())]
                )
                revenue = revenue * (1 + rate)

            revenue  = max(revenue, 0)  # revenue cannot be negative
            is_known = False

        results.append({
            'year_since_launch'     : yr_num,
            'calendar_year'         : calendar_year,
            'predicted_revenue_usd' : round(revenue, 2),
            'is_known_datapoint'    : is_known
        })

    forecast_df = pd.DataFrame(results)

    # Step 5: Print summary
    print(f"\n── Forecast (launch: {launch_year}, indication: {indication}) ──")
    print(forecast_df[['calendar_year', 'year_since_launch',
                        'predicted_revenue_usd', 'is_known_datapoint']].to_string(index=False))

    # Step 6: Plot
    plot_forecast(forecast_df, indication, launch_year, known_revenues, forecast_end_year)

    return forecast_df


# ── 5. PLOT ───────────────────────────────────────────────────────────────────

def plot_forecast(forecast_df, indication, launch_year, known_revenues, forecast_end_year):

    known    = forecast_df[forecast_df['is_known_datapoint']]
    forecast = forecast_df[~forecast_df['is_known_datapoint']]

    fig, ax = plt.subplots(figsize=(12, 6))

    # Full forecast line
    ax.plot(forecast_df['calendar_year'], forecast_df['predicted_revenue_usd'],
            'b-', linewidth=2, label='Forecast')

    # Known data points (ground truth anchors)
    if len(known) > 0:
        ax.scatter(known['calendar_year'], known['predicted_revenue_usd'],
                   color='green', s=100, zorder=5, label='Known revenues (ground truth)')

        # Vertical dashed line at the handoff point
        last_known_cal_year = known['calendar_year'].max()
        ax.axvline(x=last_known_cal_year, color='grey', linestyle='--',
                   linewidth=1, label='Extrapolation begins')

    ax.set_xlabel('Year')
    ax.set_ylabel('Revenue (USD millions)')
    ax.set_title(f'Revenue Forecast to {forecast_end_year}\n{indication} | Launched {launch_year}')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
