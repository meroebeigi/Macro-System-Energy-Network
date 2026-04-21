import matplotlib.pyplot as plt
import numpy as np

# Data for each year and each generator type
data = {
    '2015': {'onwind': 66658.826428, 'solar': 41371.360445, 'CHP': 55098.956974, 'nuc': 0.000000},
    '2016': {'onwind': 68236.854015, 'solar': 47298.838830, 'CHP': 55550.178670, 'nuc': 0.000000},
    '2017': {'onwind': 75494.502940, 'solar': 27286.192776, 'CHP': 45491.508077, 'nuc': 0.000000},
    '2018': {'onwind': 70032.804126, 'solar': 34163.022650, 'CHP': 47418.883049, 'nuc': 0.000000},
    '2019': {'onwind': 67929.086581, 'solar': 35567.627024, 'CHP': 47787.445073, 'nuc': 0.000000},
}
# Preparing the data for plotting
years = list(data.keys())
technologies = list(data['2015'].keys())
tech_data = {tech: [data[year][tech] for year in years] for tech in technologies}

# Plotting
fig, ax = plt.subplots()
colors = ['blue', 'green', 'red', 'purple']  # Different color for each technology
for tech, color in zip(technologies, colors):
    ax.plot(years, tech_data[tech], label=tech, color=color, marker='o')

ax.set_xlabel('Year')
ax.set_ylabel('Installed Capacity [MW]')
ax.set_title('Yearly Installed Capacity per Technology (2015-2019)')
ax.legend()
plt.show()


# Calculate standard deviation (variability) for each technology
std_dev = {tech: np.std(tech_data[tech]) for tech in technologies}

# Plotting with error bars
fig, ax = plt.subplots()
colors = ['blue', 'green', 'red', 'purple']  # Different color for each technology
for tech, color in zip(technologies, colors):
    ax.errorbar(years, tech_data[tech], yerr=std_dev[tech], label=tech, color=color, marker='o', capsize=5)

ax.set_xlabel('Year')
ax.set_ylabel('Installed Capacity [MW]')
ax.set_title('Yearly Installed Capacity per Technology with Variability (2015-2019)')
ax.legend()
plt.show()