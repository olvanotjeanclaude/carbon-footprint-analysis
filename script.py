import pandas as pd
import matplotlib.pyplot as plt
import os

OUTPUT_DIR = "results/tr"
os.makedirs(OUTPUT_DIR, exist_ok=True)  # Sonuç klasörü

file_path = "cloud_carbon_sample_data.csv"

df = pd.read_csv(file_path)

numeric_cols = [
    'vCPU_Hours', 'Memory_GB', 'Storage_GB',
    'Network_GB', 'Utilization_%', 'Energy_kWh',
    'Grid_Emissions_Factor_kgCO2e_per_kWh', 'Carbon_Footprint_kgCO2e'
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col])

# ÖZET METRİKLER
total_carbon = df["Carbon_Footprint_kgCO2e"].sum()
total_energy = df["Energy_kWh"].sum()
carbon_intensity = total_carbon / total_energy if total_energy > 0 else 0

print("\n### ÖZET METRİKLER ###")
print(f"Toplam CO2e: {total_carbon:.2f} kg")
print(f"Toplam enerji: {total_energy:.2f} kWh")
print(f"Karbon yoğunluğu: {carbon_intensity:.4f} kg CO2e/kWh")

# Aylık özet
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

print("\n### AYLIK ÖZET ###")
print(monthly.to_string(index=False))

# Servis özet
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

print("\n### SERVİSLER ###")
print(service_stats.to_string(index=False))

# Bölge özet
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

print("\n### BÖLGELER ###")
print(region_stats.to_string(index=False))

print("\nGrafikler oluşturuluyor...")

# Aylık trend grafiği
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(monthly["Month"], monthly["Carbon_tons"],
        marker='o', linewidth=2, markersize=8)
ax.set_title("Aylık CO2 Emisyonları")
ax.set_xlabel("Ay")
ax.set_ylabel("Metrek Ton CO2e")
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "monthly_emissions.png"), dpi=300)
plt.close()
print(f"Kaydedildi: {os.path.join(OUTPUT_DIR, 'monthly_emissions.png')}")

# Bölge emisyon grafiği
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(region_stats["Region"], region_stats["Carbon_Footprint_kgCO2e"])
ax.set_title("Bölgelere Göre Emisyonlar")
ax.set_xlabel("kg CO2e")
ax.set_ylabel("Bölge")
ax.grid(True, alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "region_emissions.png"), dpi=300)
plt.close()
print(f"Kaydedildi: {os.path.join(OUTPUT_DIR, 'region_emissions.png')}")

# Servis pasta grafiği
fig, ax = plt.subplots(figsize=(10, 8))
ax.pie(service_stats["Carbon_Footprint_kgCO2e"],
       labels=service_stats["Service"], autopct='%1.1f%%')
ax.set_title("Servislere Göre Karbon Emisyonları")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "service_emissions.png"), dpi=300)
plt.close()
print(f"Kaydedildi: {os.path.join(OUTPUT_DIR, 'service_emissions.png')}")

# Özet metrik grafiği
fig, ax = plt.subplots(figsize=(10, 6))
metrics = ['Toplam CO2e (kg)', 'Toplam Enerji (kWh)']
values = [total_carbon, total_energy]
colors = ['#e74c3c', '#3498db']
bars = ax.bar(metrics, values, color=colors)
ax.set_title("Özet Metrik Görünümü")
ax.set_ylabel("Değer")
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
            f'{val:.2f}', ha='center', va='bottom', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "summary_metrics.png"), dpi=300)
plt.close()
print(f"Kaydedildi: {os.path.join(OUTPUT_DIR, 'summary_metrics.png')}")

# Servis yoğunluğu grafiği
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
ax.set_title("Servis Bazında Karbon Yoğunluğu")
ax.set_ylabel("kg CO2e/kWh")
ax.set_xlabel("Servis")
ax.grid(True, alpha=0.3, axis='y')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "service_intensity.png"), dpi=300)
plt.close()
print(f"Kaydedildi: {os.path.join(OUTPUT_DIR, 'service_intensity.png')}")

# Şebeke yoğunluğu grafiği
fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(region_stats["Region"],
       region_stats["Grid_Emissions_Factor_kgCO2e_per_kWh"], color='#27ae60')
ax.set_title("Bölgelere Göre Şebeke Karbon Yoğunluğu")
ax.set_ylabel("kg CO2e/kWh")
ax.set_xlabel("Bölge")
ax.grid(True, alpha=0.3, axis='y')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "grid_intensity_by_region.png"), dpi=300)
plt.close()
print(f"Kaydedildi: {os.path.join(OUTPUT_DIR, 'grid_intensity_by_region.png')}")

# Excel çıktısı
excel_path = os.path.join(OUTPUT_DIR, "cloud_carbon_report.xlsx")
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Ham Veri", index=False)
    monthly.to_excel(writer, sheet_name="Aylık Özet", index=False)
    service_stats.to_excel(writer, sheet_name="Servis Analizi", index=False)
    region_stats.to_excel(writer, sheet_name="Bölge Analizi", index=False)

print(f"Excel dosyası oluşturuldu: {excel_path}")