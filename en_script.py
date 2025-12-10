import pandas as pd
import matplotlib.pyplot as plt
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUTPUT_DIR = "results/en"
os.makedirs(OUTPUT_DIR, exist_ok=True)

file_path = "cloud_carbon_sample_data.csv"
df = pd.read_csv(file_path)

numeric_cols = [
    'vCPU_Hours', 'Memory_GB', 'Storage_GB',
    'Network_GB', 'Utilization_%', 'Energy_kWh',
    'Grid_Emissions_Factor_kgCO2e_per_kWh', 'Carbon_Footprint_kgCO2e'
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col])

# SUMMARY METRICS
total_carbon = df["Carbon_Footprint_kgCO2e"].sum()
total_energy = df["Energy_kWh"].sum()
carbon_intensity = total_carbon / total_energy if total_energy > 0 else 0

print("\n### SUMMARY METRICS ###")
print(f"Total CO2e: {total_carbon:.2f} kg")
print(f"Total energy: {total_energy:.2f} kWh")
print(f"Carbon intensity: {carbon_intensity:.4f} kg CO2e/kWh")

# Monthly summary
monthly = (
    df.groupby("Month", as_index=False)
    .agg({
        "Carbon_Footprint_kgCO2e": "sum",
        "Energy_kWh": "sum",
    })
    .reset_index(drop=True)
)

monthly["Carbon_tons"] = monthly["Carbon_Footprint_kgCO2e"] / 1000
monthly["Intensity"] = (monthly["Carbon_Footprint_kgCO2e"] / monthly["Energy_kWh"]).round(4)

print("\n### MONTHLY SUMMARY ###")
print(monthly.to_string(index=False))

# Service summary
service_stats = (
    df.groupby("Service", as_index=False)
    .agg({
        "Carbon_Footprint_kgCO2e": "sum",
        "Energy_kWh": "sum",
    })
    .reset_index(drop=True)
)

service_stats["Percent"] = ((service_stats["Carbon_Footprint_kgCO2e"] / total_carbon) * 100).round(2)
service_stats = service_stats.sort_values("Carbon_Footprint_kgCO2e", ascending=False)

print("\n### SERVICES ###")
print(service_stats.to_string(index=False))

# Region summary
region_stats = (
    df.groupby("Region", as_index=False)
    .agg({
        "Carbon_Footprint_kgCO2e": "sum",
        "Energy_kWh": "sum",
        "Grid_Emissions_Factor_kgCO2e_per_kWh": "mean",
    })
    .reset_index(drop=True)
)

region_stats["Percent"] = ((region_stats["Carbon_Footprint_kgCO2e"] / total_carbon) * 100).round(2)
region_stats = region_stats.sort_values("Carbon_Footprint_kgCO2e", ascending=False)
region_stats["Grid_Emissions_Factor_kgCO2e_per_kWh"] = region_stats["Grid_Emissions_Factor_kgCO2e_per_kWh"].round(3)

print("\n### REGIONS ###")
print(region_stats.to_string(index=False))

print("\nGenerating charts...")

# Monthly trend chart
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(monthly["Month"], monthly["Carbon_tons"],
        marker='o', linewidth=2, markersize=8)
ax.set_title("Monthly CO2 Emissions")
ax.set_xlabel("Month")
ax.set_ylabel("Metric Tons CO2e")
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "monthly_emissions.png"), dpi=300)
plt.close()
print(f"Saved: {os.path.join(OUTPUT_DIR, 'monthly_emissions.png')}")

# Region emissions chart
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(region_stats["Region"], region_stats["Carbon_Footprint_kgCO2e"])
ax.set_title("Emissions by Region")
ax.set_xlabel("kg CO2e")
ax.set_ylabel("Region")
ax.grid(True, alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "region_emissions.png"), dpi=300)
plt.close()
print(f"Saved: {os.path.join(OUTPUT_DIR, 'region_emissions.png')}")

# Service pie chart
fig, ax = plt.subplots(figsize=(10, 8))
ax.pie(service_stats["Carbon_Footprint_kgCO2e"],
       labels=service_stats["Service"], autopct='%1.1f%%')
ax.set_title("Carbon Emissions by Service")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "service_emissions.png"), dpi=300)
plt.close()
print(f"Saved: {os.path.join(OUTPUT_DIR, 'service_emissions.png')}")

# Summary metrics chart
fig, ax = plt.subplots(figsize=(10, 6))
metrics = ['Total CO2e (kg)', 'Total Energy (kWh)']
values = [total_carbon, total_energy]
colors = ['#e74c3c', '#3498db']
bars = ax.bar(metrics, values, color=colors)
ax.set_title("Summary Metrics Overview")
ax.set_ylabel("Value")
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
            f'{val:.2f}', ha='center', va='bottom', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "summary_metrics.png"), dpi=300)
plt.close()
print(f"Saved: {os.path.join(OUTPUT_DIR, 'summary_metrics.png')}")

# Service intensity chart
service_intensity = (
    df.groupby("Service")
    .agg({
        "Carbon_Footprint_kgCO2e": "sum",
        "Energy_kWh": "sum",
    })
    .reset_index()
)
service_intensity["Intensity"] = (
    service_intensity["Carbon_Footprint_kgCO2e"] / service_intensity["Energy_kWh"]
).round(4)
service_intensity = service_intensity.sort_values("Intensity", ascending=False)

fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(service_intensity["Service"], service_intensity["Intensity"], color='#1abc9c')
ax.set_title("Carbon Intensity by Service")
ax.set_ylabel("kg CO2e/kWh")
ax.set_xlabel("Service")
ax.grid(True, alpha=0.3, axis='y')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "service_intensity.png"), dpi=300)
plt.close()
print(f"Saved: {os.path.join(OUTPUT_DIR, 'service_intensity.png')}")

# Grid intensity chart
fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(region_stats["Region"],
       region_stats["Grid_Emissions_Factor_kgCO2e_per_kWh"], color='#27ae60')
ax.set_title("Grid Carbon Intensity by Region")
ax.set_ylabel("kg CO2e/kWh")
ax.set_xlabel("Region")
ax.grid(True, alpha=0.3, axis='y')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "grid_intensity_by_region.png"), dpi=300)
plt.close()
print(f"Saved: {os.path.join(OUTPUT_DIR, 'grid_intensity_by_region.png')}")

# Create formatted Excel workbook
wb = Workbook()
wb.remove(wb.active)  # Remove default sheet

# Define styles
header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=12)
header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
total_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
total_font = Font(bold=True, size=11)
border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# ===== SUMMARY SHEET =====
summary_sheet = wb.create_sheet("Summary", 0)
summary_sheet['A1'] = "Cloud Carbon Footprint Analysis"
summary_sheet['A1'].font = Font(bold=True, size=14, color="1F4E78")
summary_sheet.merge_cells('A1:D1')

summary_sheet['A3'] = "Metric"
summary_sheet['B3'] = "Value"
summary_sheet['C3'] = "Unit"

for cell in ['A3', 'B3', 'C3']:
    summary_sheet[cell].fill = header_fill
    summary_sheet[cell].font = header_font
    summary_sheet[cell].alignment = header_alignment
    summary_sheet[cell].border = border

summary_sheet['A4'] = "Total CO2e Emissions"
summary_sheet['B4'] = total_carbon
summary_sheet['C4'] = "kg"

summary_sheet['A5'] = "Total Energy Usage"
summary_sheet['B5'] = total_energy
summary_sheet['C5'] = "kWh"

summary_sheet['A6'] = "Carbon Intensity"
summary_sheet['B6'] = carbon_intensity
summary_sheet['C6'] = "kg CO2e/kWh"

for row in summary_sheet.iter_rows(min_row=4, max_row=6, min_col=1, max_col=3):
    for cell in row:
        cell.border = border
        if cell.column == 2:
            cell.number_format = '#,##0.00'

summary_sheet.column_dimensions['A'].width = 25
summary_sheet.column_dimensions['B'].width = 15
summary_sheet.column_dimensions['C'].width = 15

# ===== RAW DATA SHEET =====
raw_sheet = wb.create_sheet("Raw Data")
raw_sheet.append(df.columns.tolist())
for row in df.values:
    raw_sheet.append(row.tolist())

# Format header
for cell in raw_sheet[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = header_alignment
    cell.border = border

# Auto width and format columns
for col_num, column in enumerate(raw_sheet.columns, 1):
    col_letter = get_column_letter(col_num)
    raw_sheet.column_dimensions[col_letter].width = 18
    
    for row_num, cell in enumerate(column, 1):
        cell.border = border
        if row_num > 1:
            if col_num > 3:  # Numeric columns
                cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')

raw_sheet.freeze_panes = 'A2'

# ===== MONTHLY SUMMARY SHEET =====
monthly_sheet = wb.create_sheet("Monthly Summary")
monthly_sheet.append(monthly.columns.tolist())
for row in monthly.values:
    monthly_sheet.append(row.tolist())

for cell in monthly_sheet[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = header_alignment
    cell.border = border

for col_num, column in enumerate(monthly_sheet.columns, 1):
    col_letter = get_column_letter(col_num)
    monthly_sheet.column_dimensions[col_letter].width = 18
    
    for row_num, cell in enumerate(column, 1):
        cell.border = border
        if row_num > 1 and col_num > 1:
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')

monthly_sheet.freeze_panes = 'A2'

# ===== SERVICE ANALYSIS SHEET =====
service_sheet = wb.create_sheet("Service Analysis")
service_sheet.append(service_stats.columns.tolist())
for row in service_stats.values:
    service_sheet.append(row.tolist())

for cell in service_sheet[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = header_alignment
    cell.border = border

colors = ["E2EFDA", "FCE4D6", "E2F0D9", "FFF2CC"]
for row_num, row in enumerate(service_sheet.iter_rows(min_row=2, max_row=len(service_stats)+1), 0):
    for col_num, cell in enumerate(row, 1):
        cell.border = border
        if col_num > 1:
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')
        if row_num < len(colors):
            cell.fill = PatternFill(start_color=colors[row_num], end_color=colors[row_num], fill_type="solid")

service_sheet.column_dimensions['A'].width = 15
for col_num in range(2, len(service_stats.columns)+1):
    service_sheet.column_dimensions[get_column_letter(col_num)].width = 18

# ===== REGION ANALYSIS SHEET =====
region_sheet = wb.create_sheet("Region Analysis")
region_sheet.append(region_stats.columns.tolist())
for row in region_stats.values:
    region_sheet.append(row.tolist())

for cell in region_sheet[1]:
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = header_alignment
    cell.border = border

for row_num, row in enumerate(region_sheet.iter_rows(min_row=2, max_row=len(region_stats)+1), 0):
    for col_num, cell in enumerate(row, 1):
        cell.border = border
        if col_num > 1:
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')
        if row_num < len(colors):
            cell.fill = PatternFill(start_color=colors[row_num], end_color=colors[row_num], fill_type="solid")

region_sheet.column_dimensions['A'].width = 15
for col_num in range(2, len(region_stats.columns)+1):
    region_sheet.column_dimensions[get_column_letter(col_num)].width = 18

excel_path = os.path.join(OUTPUT_DIR, "cloud_carbon_report.xlsx")
wb.save(excel_path)
print(f"Excel file created: {excel_path}")