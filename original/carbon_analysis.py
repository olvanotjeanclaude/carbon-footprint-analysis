"""
Cloud Carbon Footprint Analysis Tool
For continuous monitoring and reporting
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

# Load data
df = pd.read_csv('cloud_carbon_sample_data.csv')

print("=" * 70)
print("CLOUD DATA CENTER CARBON FOOTPRINT ANALYSIS")
print("=" * 70)
print(f"\nData loaded: {len(df)} records")
print(f"Date range: {df['Month'].min()} to {df['Month'].max()}")
print(f"Regions: {', '.join(df['Region'].unique())}")
print(f"Services: {', '.join(df['Service'].unique())}")

# ===== SUMMARY STATISTICS =====
print("\n" + "=" * 70)
print("SUMMARY STATISTICS")
print("=" * 70)

total_carbon_kg = df['Carbon_Footprint_kgCO2e'].sum()
total_carbon_tons = total_carbon_kg / 1000
total_energy = df['Energy_kWh'].sum()
avg_intensity = total_carbon_kg / total_energy

print(f"\n📊 OVERALL METRICS:")
print(f"   Total Carbon Footprint: {total_carbon_kg:,.0f} kg CO2e ({total_carbon_tons:.2f} metric tons)")
print(f"   Total Energy Consumed: {total_energy:,.0f} kWh")
print(f"   Carbon Intensity: {avg_intensity:.4f} kg CO2e/kWh")
print(f"   Average per month: {total_carbon_tons / len(df['Month'].unique()):.2f} metric tons CO2e")
print(f"   Annualized projection: {(total_carbon_tons / 5 * 12):.2f} metric tons CO2e/year")

# ===== MONTHLY ANALYSIS =====
print("\n" + "=" * 70)
print("MONTHLY TREND ANALYSIS")
print("=" * 70)

monthly = df.groupby('Month').agg({
    'Carbon_Footprint_kgCO2e': 'sum',
    'Energy_kWh': 'sum',
    'vCPU_Hours': 'sum'
}).reset_index()

monthly['Carbon_tCO2e'] = monthly['Carbon_Footprint_kgCO2e'] / 1000
monthly['Intensity'] = monthly['Carbon_Footprint_kgCO2e'] / monthly['Energy_kWh']
monthly['Change_%'] = monthly['Carbon_Footprint_kgCO2e'].pct_change() * 100

print(f"\n{'Month':<12} {'Carbon (kg)':<15} {'Carbon (tons)':<15} {'Energy (kWh)':<15} {'Change %':<12}")
print("-" * 70)
for idx, row in monthly.iterrows():
    change_str = f"{row['Change_%']:+.1f}%" if pd.notna(row['Change_%']) else "baseline"
    print(f"{row['Month']:<12} {row['Carbon_Footprint_kgCO2e']:>12,.0f}  {row['Carbon_tCO2e']:>13.3f}  {row['Energy_kWh']:>13,.0f}  {change_str:>11}")

highest_month = monthly.loc[monthly['Carbon_Footprint_kgCO2e'].idxmax()]
print(f"\n⬆️  Highest month: {highest_month['Month']} with {highest_month['Carbon_tCO2e']:.2f} metric tons CO2e")

# ===== SERVICE ANALYSIS =====
print("\n" + "=" * 70)
print("SERVICE BREAKDOWN ANALYSIS")
print("=" * 70)

service = df.groupby('Service').agg({
    'Carbon_Footprint_kgCO2e': 'sum',
    'Energy_kWh': 'sum',
    'vCPU_Hours': 'sum'
}).reset_index().sort_values('Carbon_Footprint_kgCO2e', ascending=False)

service['Carbon_tCO2e'] = service['Carbon_Footprint_kgCO2e'] / 1000
service['Percentage'] = (service['Carbon_Footprint_kgCO2e'] / service['Carbon_Footprint_kgCO2e'].sum()) * 100
service['Intensity'] = service['Carbon_Footprint_kgCO2e'] / service['Energy_kWh']

print(f"\n{'Service':<12} {'Carbon (kg)':<15} {'Carbon (tons)':<15} {'Percentage':<12} {'Intensity':<15}")
print("-" * 70)
for idx, row in service.iterrows():
    bar = "█" * int(row['Percentage'] / 2)
    print(f"{row['Service']:<12} {row['Carbon_Footprint_kgCO2e']:>12,.0f}  {row['Carbon_tCO2e']:>13.3f}  {row['Percentage']:>10.1f}%  {row['Intensity']:>13.4f}")

print(f"\n🏆 Top emitter: {service.iloc[0]['Service']} ({service.iloc[0]['Percentage']:.1f}%)")

# ===== REGIONAL ANALYSIS =====
print("\n" + "=" * 70)
print("REGIONAL ANALYSIS")
print("=" * 70)

regional = df.groupby('Region').agg({
    'Carbon_Footprint_kgCO2e': 'sum',
    'Energy_kWh': 'sum',
    'Grid_Emissions_Factor_kgCO2e_per_kWh': 'mean'
}).reset_index().sort_values('Carbon_Footprint_kgCO2e', ascending=False)

regional['Carbon_tCO2e'] = regional['Carbon_Footprint_kgCO2e'] / 1000
regional['Percentage'] = (regional['Carbon_Footprint_kgCO2e'] / regional['Carbon_Footprint_kgCO2e'].sum()) * 100

print(f"\n{'Region':<18} {'Carbon (kg)':<15} {'Carbon (tons)':<15} {'Percentage':<12} {'Grid Intensity':<15}")
print("-" * 70)
for idx, row in regional.iterrows():
    print(f"{row['Region']:<18} {row['Carbon_Footprint_kgCO2e']:>12,.0f}  {row['Carbon_tCO2e']:>13.3f}  {row['Percentage']:>10.1f}%  {row['Grid_Emissions_Factor_kgCO2e_per_kWh']:>13.4f}")

cleanest = regional.loc[regional['Grid_Emissions_Factor_kgCO2e_per_kWh'].idxmin()]
print(f"\n🟢 Cleanest region: {cleanest['Region']} (Grid: {cleanest['Grid_Emissions_Factor_kgCO2e_per_kWh']:.4f} kg CO2e/kWh)")

dirtiest = regional.loc[regional['Grid_Emissions_Factor_kgCO2e_per_kWh'].idxmax()]
print(f"🔴 Most carbon-intensive: {dirtiest['Region']} (Grid: {dirtiest['Grid_Emissions_Factor_kgCO2e_per_kWh']:.4f} kg CO2e/kWh)")

ratio = dirtiest['Grid_Emissions_Factor_kgCO2e_per_kWh'] / cleanest['Grid_Emissions_Factor_kgCO2e_per_kWh']
print(f"   Migration opportunity: {ratio:.1f}x cleaner by moving to {cleanest['Region']}")

# ===== UTILIZATION ANALYSIS =====
print("\n" + "=" * 70)
print("UTILIZATION ANALYSIS")
print("=" * 70)

avg_util = df[df['Utilization_%'].notna()]['Utilization_%'].mean()
print(f"\n📈 Average resource utilization: {avg_util:.1f}%")
print(f"   Wasted capacity: {100 - avg_util:.1f}%")
print(f"   Carbon savings if at 80% util: {(total_carbon_kg * (100 - avg_util) / (100 - 80)):,.0f} kg CO2e/month")

# ===== VISUALIZATIONS =====
print("\n" + "=" * 70)
print("GENERATING VISUALIZATIONS...")
print("=" * 70)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Cloud Data Center Carbon Footprint Analysis', fontsize=16, fontweight='bold')

# 1. Monthly Trend
ax1 = axes[0, 0]
monthly.plot(x='Month', y='Carbon_Footprint_kgCO2e', ax=ax1, legend=False, color='#e74c3c', marker='o', linewidth=2)
ax1.set_title('Monthly Carbon Emissions Trend', fontweight='bold', fontsize=12)
ax1.set_xlabel('Month')
ax1.set_ylabel('Carbon Emissions (kg CO2e)')
ax1.grid(True, alpha=0.3)
for i, row in monthly.iterrows():
    ax1.text(i, row['Carbon_Footprint_kgCO2e'], f"{row['Carbon_Footprint_kgCO2e']:.0f}", ha='center', va='bottom')

# 2. Service Breakdown (Pie)
ax2 = axes[0, 1]
colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#95a5a6']
ax2.pie(service['Carbon_Footprint_kgCO2e'], labels=service['Service'], autopct='%1.1f%%', 
        colors=colors[:len(service)], startangle=90)
ax2.set_title('Carbon Footprint by Service', fontweight='bold', fontsize=12)

# 3. Regional Comparison (Bar)
ax3 = axes[1, 0]
regional.plot(x='Region', y='Carbon_Footprint_kgCO2e', kind='bar', ax=ax3, legend=False, color='#3498db')
ax3.set_title('Carbon Emissions by Region', fontweight='bold', fontsize=12)
ax3.set_xlabel('Region')
ax3.set_ylabel('Carbon Emissions (kg CO2e)')
ax3.tick_params(axis='x', rotation=45)
ax3.grid(True, alpha=0.3, axis='y')

# 4. Grid Intensity by Region
ax4 = axes[1, 1]
regional_sorted = regional.sort_values('Grid_Emissions_Factor_kgCO2e_per_kWh')
ax4.barh(regional_sorted['Region'], regional_sorted['Grid_Emissions_Factor_kgCO2e_per_kWh'], color='#2ecc71')
ax4.set_title('Grid Carbon Intensity by Region', fontweight='bold', fontsize=12)
ax4.set_xlabel('Grid Emissions Factor (kg CO2e/kWh)')
ax4.grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig('cloud_carbon_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: cloud_carbon_analysis.png")

# ===== RECOMMENDATIONS =====
print("\n" + "=" * 70)
print("OPTIMIZATION RECOMMENDATIONS")
print("=" * 70)

print(f"\n1. SERVICE OPTIMIZATION:")
print(f"   • {service.iloc[0]['Service']} accounts for {service.iloc[0]['Percentage']:.1f}% of emissions")
print(f"   • Recommendation: Optimize {service.iloc[0]['Service']} instances")
print(f"   • Potential savings: {service.iloc[0]['Carbon_Footprint_kgCO2e'] * 0.10:.0f} kg CO2e/month (10% efficiency)")

print(f"\n2. REGIONAL OPTIMIZATION:")
print(f"   • {dirtiest['Region']} is {ratio:.1f}x more carbon-intensive than {cleanest['Region']}")
if dirtiest['Percentage'] > 15:
    potential_savings = dirtiest['Carbon_Footprint_kgCO2e'] * (1 - 1/ratio)
    print(f"   • Opportunity: Migrate workloads to {cleanest['Region']}")
    print(f"   • Potential savings: {potential_savings:.0f} kg CO2e/month ({(1-1/ratio)*100:.1f}%)")

print(f"\n3. UTILIZATION IMPROVEMENT:")
print(f"   • Current average utilization: {avg_util:.1f}%")
print(f"   • Target: 80%")
print(f"   • Potential savings: {(total_carbon_kg * (100 - avg_util) / (100 - 80)):.0f} kg CO2e/month")

print(f"\n4. GROWTH MANAGEMENT:")
trend = (monthly.iloc[-1]['Carbon_Footprint_kgCO2e'] - monthly.iloc[0]['Carbon_Footprint_kgCO2e']) / monthly.iloc[0]['Carbon_Footprint_kgCO2e'] * 100
print(f"   • Monthly growth rate: {trend/4:.1f}% (over 4 months)")
print(f"   • Without intervention, annual emissions: {(total_carbon_kg / 5 * 12):.0f} kg CO2e")

print("\n" + "=" * 70)
print("Analysis complete! Chart saved as 'cloud_carbon_analysis.png'")
print("=" * 70)
