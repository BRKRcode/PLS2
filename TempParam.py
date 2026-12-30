#pip install brukeropus

from brukeropus import read_opus, find_opus_files

filepath = r"C:\Users\Michael.Shea\OneDrive - Bruker Physik GmbH\Desktop\Misc\2026 KPI\Model Development_PLS2\PLS2_Product\2026-12-23\PLS2_Product_PLS2_20261223_164450.0"
data = read_opus(filepath)
#print(data)

data.print_parameters()
#I want PKA (ADC Count=Peak Amplitude)

print(data.params)

print(data.params.FD1)