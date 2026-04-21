# %% Importing packages
import pypsa
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# %% Nested functions
def annuity(n,r):
    """Calculate the annuity factor for an asset with lifetime n years and
    discount rate of r"""
    if r > 0:
        return r/(1.-1./(1.+r)**n)
    else:
        return 1/n
    

def import_data(dataset):
    """Import datasets from .csv files"""
    df = pd.read_csv(dataset,sep=',',index_col='utc_timestamp',skipfooter = 23)
    df = df.drop(labels = '2018-12-31T23:00:00Z')
    df.index = pd.to_datetime(df.index)
    df = df.fillna(method='ffill')
    df_load = df['GB_UKM_load_actual_entsoe_transparency']
    df_solar_cap = df['GB_UKM_solar_capacity']
    df_solar_gen = df['GB_UKM_solar_generation_actual']
    df_offwind_cap = df['GB_UKM_wind_offshore_capacity']
    df_offwind_gen = df['GB_UKM_wind_offshore_generation_actual']
    df_onwind_cap = df['GB_UKM_wind_onshore_capacity']
    df_onwind_gen = df['GB_UKM_wind_onshore_generation_actual']
    return df_load, df_solar_cap, df_solar_gen, df_offwind_cap, df_offwind_gen, df_onwind_cap, df_onwind_gen

# %% Assumptions

# Discount rates
dr = 0.07       # For all technologies except rooftop PV https://arxiv.org/pdf/1906.06936.pdf

# Overnight costs
c0_onwind = 910000      # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_offwind = 2506000    # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_solar = 425000       # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_hydro = 2000000      # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_bat = 1146000        # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_bat_inv = 310000     # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_OCGT = 560000        # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_CHP = 600000         # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_GB = 63000           # [€/MW] https://arxiv.org/pdf/1906.06936.pdf assumes centralised gas boilers
c0_HP = 933000          # [€/MW] https://arxiv.org/pdf/1906.06936.pdf assumes centralised heat pumps
c0_nuc = 5250000        # [€/MW] https://energy.ec.europa.eu/system/files/2020-10/final_report_levelised_costs_0.pdf for america, not UK. Assumed to be similar enough

# FOM - Fixed Operation and Maintenance
FOM_onwind = 0.033      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_offwind = 0.03      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_solar = 0.03        # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_hydro = 0.01         # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_bat = 0             # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_bat_inv = 0.03      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_ROR = 0.02          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_OCGT = 0.033        # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_CHP = 0.03          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_GB = 0.015          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_HP = 0.035          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_nuc = 117730/c0_nuc # [%/a] https://www.statista.com/statistics/519144/power-plant-operation-and-maintenance-costs-in-the-us-by-technology/


# Lifetime
n_onwind = 30   # [years] https://arxiv.org/pdf/1906.06936.pdf
n_offwind = 25  # [years] https://arxiv.org/pdf/1906.06936.pdf
n_solar = 25    # [years] https://arxiv.org/pdf/1906.06936.pdf 
n_hydro = 80    # [years] https://arxiv.org/pdf/1906.06936.pdf
n_bat = 15      # [years] https://arxiv.org/pdf/1906.06936.pdf
n_bat_inv = 20  # [years] https://arxiv.org/pdf/1906.06936.pdf
n_ROR = 80      # [years] https://arxiv.org/pdf/1906.06936.pdf 
n_OCGT = 25     # [years] https://arxiv.org/pdf/1906.06936.pdf 
n_CHP = 25      # [years] https://arxiv.org/pdf/1906.06936.pdf 
n_GB = 20       # [years] https://arxiv.org/pdf/1906.06936.pdf 
n_HP = 20       # [years] https://arxiv.org/pdf/1906.06936.pdf
n_nuc = 40      # [years] based on the average of british nuclear power plants 

# Fuel costs
c_gas = 21.6    # [€/MWh] https://arxiv.org/pdf/1906.06936.pdf
c_nuc = 10      # [€/MWh] https://energy.ec.europa.eu/system/files/2020-10/final_report_levelised_costs_0.pdf

# Efficiencies
eta_OCGT = 0.39         # https://arxiv.org/pdf/1906.06936.pdf
eta_CHP = 0.47          # https://arxiv.org/pdf/1906.06936.pdf
eta_nuc = 0.36          # https://energy.ec.europa.eu/system/files/2020-10/final_report_levelised_costs_0.pdf
eta_hydro_in = 0.87     # https://arxiv.org/pdf/1906.06936.pdf
eta_hydro_out = 0.87    # https://arxiv.org/pdf/1906.06936.pdf
eta_bat_in = 0.9        # https://arxiv.org/pdf/1906.06936.pdf
eta_bat_out = 0.9       # https://arxiv.org/pdf/1906.06936.pdf

# Stand-by losses
SL_bat = 0.001/24       # https://ens.dk/sites/ens.dk/files/Analyser/technology_data_catalogue_for_energy_storage.pdf            

# Energy capacities
cap_hydro = 360+400+300+1800     # [MW] https://www.withouthotair.com/c26/page_191.shtml https://utilityweek.co.uk/inside-1bn-pumped-hydro-plans-to-more-than-double-britains-electricity-storage/
cap_e_hydro = 1300+10000+6300+9100  # [MWh] https://www.withouthotair.com/c26/page_191.shtml

# CO2 limits
co2_lim_1990 = 561770000            # [tonne] https://www.macrotrends.net/countries/GBR/united-kingdom/carbon-co2-emissions
co2_lim_2019 = 348920000            # [tonne] https://www.macrotrends.net/countries/GBR/united-kingdom/carbon-co2-emissions
co2_lim_2035 = co2_lim_1990*0.22    # [tonne] https://www.gov.uk/government/news/uk-enshrines-new-target-in-law-to-slash-emissions-by-78-by-2035

# Roughly 24 % stems from electricity production https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1064923/2021-provisional-emissions-statistics-report.pdf
co2_lim_1990 = co2_lim_1990*0.24    # [tonne] 
co2_lim_2019 = co2_lim_2019*0.24    # [tonne]
co2_lim_2035 = co2_lim_2035*0.24    # [tonne]
# co2_lim_range = [co2_lim_1990, co2_lim_2019, co2_lim_2035,1*10**7,0.5*10**7, 0]
co2_lim_range = np.linspace(20000000,18750000.,num=5)
# co2_lim_range = [0]
# CO2 lim at which 56.86 euro/tonne CO2 or 50 pund per tonne: co2_lim_range =19873046 or 19873046/0.24 = 82804358.33

# %% Importing data
df_load, df_solar_cap, df_solar_gen, df_offwind_cap, df_offwind_gen, df_onwind_cap, df_onwind_gen = import_data('time_series_60min_singleindex_filtered.csv')
# https://data.open-power-system-data.org/time_series/



# %% Initialise network
network = pypsa.Network()
hours_in_2019 = pd.date_range('2019-01-01T00:00Z','2019-12-31T23:00Z', freq='H')
network.set_snapshots(hours_in_2019)

network.add("Bus","electricity bus")

# Add load to the bus
network.add("Load",
            "load", 
            bus="electricity bus", 
            p_set=df_load)

# Add carriers to the network
network.add("Carrier","wind")
#network.add("Carrier","offwind")
network.add("Carrier","solar")
network.add("Carrier","hydro")
network.add("Carrier","battery")
#network.add("Carrier","ROR")
network.add("Carrier","gas",co2_emissions = 0.19)
network.add("Carrier","nuc")

# Add onshore wind generator
capital_cost_onwind = annuity(n_onwind,dr)*c0_onwind*(1+FOM_onwind)
CF_onwind = df_onwind_gen/df_onwind_cap
network.add("Generator",
            "onwind",
            bus="electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_onwind)


# Add utility scale solar plants
capital_cost_solar = annuity(n_solar,dr)*c0_solar*(1+FOM_solar)
CF_solar = df_solar_gen/df_solar_cap
CF_solar = [x if x<1. else 1. for x in CF_solar]
network.add("Generator",
            "solar",
            bus="electricity bus",
            p_nom_extendable=True,
            carrier="solar",
            capital_cost =  capital_cost_solar,
            marginal_cost = 0,
            p_max_pu=CF_solar)




# Add CHP plant
capital_cost_CHP = annuity(n_CHP,dr)*c0_CHP*(1+FOM_CHP) # in €/MW
marginal_cost_CHP = c_gas/eta_CHP # in €/MWh_el
network.add("Generator",
            "CHP",
            bus="electricity bus",
            p_nom_extendable=True,
            carrier="gas",
            #p_nom_max=1000,
            capital_cost = capital_cost_CHP,
            marginal_cost = marginal_cost_CHP)

# Add nuclear plant
capital_cost_nuc = annuity(n_nuc,dr)*c0_nuc*(1+FOM_nuc) # in €/MW
marginal_cost_nuc = c_nuc/eta_nuc # in €/MWh_el
network.add("Generator",
            "nuc",
            bus="electricity bus",
            p_nom_extendable=True,
            carrier="nuc",
            #p_nom_max=1000,
            capital_cost = capital_cost_nuc,
            marginal_cost = marginal_cost_nuc)

## Storage
# Pumped hydro storage
capital_cost_hydro = annuity(n_hydro,dr)*c0_hydro*(1+FOM_hydro)
# Create a new bus
network.add("Bus",
            "hydro bus",
            carrier = "hydro")
# Connect the store to the bus
network.add("Store",
            "PHS",
            bus = "hydro bus",
            #e_nom_extendable = True,
            e_nom = cap_e_hydro,
            e_cyclic = True,
            capital_cost = capital_cost_hydro)

# Add the link water pumping, which transport energy from electricity to hydro
# with 87 % efficiency (cost assumed to be included in hydro as I couldn't find any cost of conversion)
network.add("Link",
            "water pumping",
            bus0 = "electricity bus",
            bus1 = "hydro bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro,
            efficiency = eta_hydro_in)

# Add link converting energy from the water into electricity
network.add("Link",
            "water to electricity",
            bus0 = "hydro bus",
            bus1 = "electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro,
            efficiency = eta_hydro_out)

# Add battery storage
capital_cost_bat = annuity(n_bat,dr)*c0_bat*(1+FOM_bat)

network.add("Bus",
            "battery bus",
            carrier = "battery")

# Connect store to the bus
network.add("Store",
            "battery storage",
            bus = "battery bus",
            e_nom_extendable = True,
            e_cyclic = True,
            standing_loss = SL_bat,
            capital_cost = capital_cost_bat)
# Add inverter/charger to charge the batteries
capital_cost_bat_inv = (annuity(n_bat_inv,dr)*c0_bat_inv*(1+FOM_bat_inv))/2
network.add("Link",
            "charger",
            bus0 = "electricity bus",
            bus1 = "battery bus",
            p_nom_extendable = True,
            efficiency = eta_bat_in,
            capital_cost = capital_cost_bat_inv)

# Add inverter to convert battery power to electricity
network.add("Link",
            "inverter",
            bus0 = "battery bus",
            bus1 = "electricity bus",
            p_nom_extendable = True,
            efficiency = eta_bat_out,
            capital_cost = capital_cost_bat_inv)

# %% Solving the problem using Gurobi
Res_Eprice = []
Res_Cap =[]
Res_Mix =[]
Res_global_constraint_constant = []
Res_global_constraint_mu = []
i = 0
for i in range(len(co2_lim_range)):
    # add CO2 constraint
    co2_lim = co2_lim_range[i]
    network.add("GlobalConstraint",
                "co2_limit",
                type = "primary_energy",
                carrier_attribute="co2_emissions",
                sense="<=",
                constant=co2_lim)
    network.lopf(network.snapshots,
                 pyomo = False,
                 solver_name='gurobi')
    # Saving results
    Res_Eprice.append(network.objective/network.loads_t.p.sum())    # [€/MWh]
    Cap = network.generators.p_nom_opt.tolist()
    Mix = network.generators_t.p.sum().tolist()
    Mix.append(network.links_t.p1['inverter'].sum()*(-1))
    Mix.append(network.links_t.p1['water to electricity'].sum()*(-1))
    Res_Cap.append(Cap) # [MW]
    Res_Mix.append(Mix)
    Res_global_constraint_constant.append(network.global_constraints.constant)
    Res_global_constraint_mu.append(network.global_constraints.mu)
    network.remove("GlobalConstraint",
                   "co2_limit")

print(Res_global_constraint_constant)
print(Res_global_constraint_mu)

# %% Plots
# Selecting the first scenario for the pie chart
data_for_pie_chart = Res_Mix[0]  # Ensure this is a 1D list

labels = ['Onshore wind', 'Solar', 'CHP', 'Nuclear', 'Battery', 'PHS']
colors = ['blue', 'orange', 'red', 'green', 'grey', 'cyan']
explode = [0, 0, 0, 0, 0, 0.1]  # Only explode the last slice (PHS)

fig, ax = plt.subplots()
ax.pie(data_for_pie_chart, colors=colors, labels=labels, explode=explode, autopct='%1.1f%%', startangle=140, wedgeprops={'linewidth': 0})
ax.axis('equal')
ax.legend(labels, title="Energy Sources", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
ax.set_title('Electricity mix', y=1.07)

plt.show()
# Winter plot


    
fig1, RES1 = plt.subplots()
RES1.plot(network.loads_t.p['load'][0:168], color='black', label='Demand')
RES1.plot(network.generators_t.p['onwind'][0:168], color='blue', label='Onshore wind')
#RES1.plot(network.generators_t.p['offwind'][0:168], color='cyan', label='Offshore wind')
RES1.plot(network.generators_t.p['solar'][0:168], color='orange', label='Solar')
RES1.plot(network.generators_t.p['CHP'][0:168], color='red', label='CHP')
#RES1.plot(network.generators_t.p['OCGT'][0:168], color='brown', label='Gas (OCGT)')
RES1.plot(network.generators_t.p['nuc'][0:168], color='green', label='Nuclear')
RES1.plot(network.links_t.p1['water to electricity'][0:168]*(-1),label = 'PHS')
RES1.plot(network.links_t.p1['inverter'][0:168]*(-1),label = 'Battery')
RES1.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
fig1.autofmt_xdate()
RES1.set_title('Dispatch time series for the first week of January, 2019')
RES1.set_xlabel('Date')
RES1.set_ylabel('Demand and generation [MW]')

# Summer plot
fig2, RES2 = plt.subplots()
RES2.plot(network.loads_t.p['load'][4345:4513], color='black', label='Demand')
RES2.plot(network.generators_t.p['onwind'][4345:4513], color='blue', label='Onshore wind')
# RES2.plot(network.generators_t.p['offwind'][4345:4513], color='cyan', label='Offshore wind')
RES2.plot(network.generators_t.p['solar'][4345:4513], color='orange', label='Solar')
RES2.plot(network.generators_t.p['CHP'][4345:4513], color='red', label='CHP')
# RES2.plot(network.generators_t.p['OCGT'][4345:4513], color='brown', label='Gas (OCGT)')
RES2.plot(network.generators_t.p['nuc'][4345:4513], color='green', label='Nuclear')
RES2.plot(network.links_t.p1['water to electricity'][4345:4513]*(-1),label = 'PHS')
RES2.plot(network.links_t.p1['inverter'][4345:4513]*(-1),label = 'Battery')
RES2.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
fig2.autofmt_xdate()
RES2.set_title('Dispatch time series for the first week of July, 2019')
RES2.set_xlabel('Date')
RES2.set_ylabel('Demand and generation [MW]')


# Adjustable date plot
date1 = '2019-01-29'
date2 = '2019-01-31'
fig2, RES2 = plt.subplots()
RES2.plot(network.loads_t.p['load'][date1:date2], color='black', label='Demand')
RES2.plot(network.generators_t.p['onwind'][date1:date2], color='blue', label='Onshore wind')
# RES2.plot(network.generators_t.p['offwind'][4345:4513], color='cyan', label='Offshore wind')
RES2.plot(network.generators_t.p['solar'][date1:date2], color='orange', label='Solar')
RES2.plot(network.generators_t.p['CHP'][date1:date2], color='red', label='CHP')
# RES2.plot(network.generators_t.p['OCGT'][date1:date2], color='brown', label='Gas (OCGT)')
RES2.plot(network.generators_t.p['nuc'][date1:date2], color='green', label='Nuclear')
RES2.plot(network.links_t.p1['water to electricity'][date1:date2]*(-1),label = 'PHS')
RES2.plot(network.links_t.p1['inverter'][date1:date2]*(-1),label = 'Battery')
RES2.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
fig2.autofmt_xdate()
RES2.set_title('Dispatch time series for the last three days of January, 2019')
RES2.set_xlabel('Date')
RES2.set_ylabel('Demand and generation [MW]')

# Pie chart
labels = ['Onshore wind',
          'Solar',
          'CHP'
          ]
sizes = [network.generators_t.p['onwind'].sum(),
         network.generators_t.p['solar'].sum(),
         network.generators_t.p['CHP'].sum()]
colors = ['blue','orange','red']
fig3, RES3 = plt.subplots()
RES3.pie(sizes, 
        colors=colors, 
        labels=labels, 
        wedgeprops={'linewidth':0},autopct='%1.1f%%')
RES3.axis('equal')
RES3.set_title('Electricity mix', y=1.07)

# Plotting for the entire year to see when the storage technologies becomes relevant
fig4, RES4 = plt.subplots()
RES4.plot(network.links_t.p1['water to electricity']['2019-01-30']*(-1),label = 'PHS')
RES4.plot(network.links_t.p1['inverter']['2019-01-30']*(-1),label = 'Battery')
fig4.autofmt_xdate()
RES4.set_title('Dispatch time series for storage technologies throughout 2019')
RES4.set_xlabel('Date')
RES4.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
RES4.set_ylabel('Generation [MW]')

fig4, RES4 = plt.subplots()
RES4.plot(network.links_t.p1['water to electricity']*(-1),label = 'PHS')
RES4.plot(network.links_t.p1['inverter']*(-1),label = 'Battery')
fig4.autofmt_xdate()
RES4.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
RES4.set_title('Dispatch time series for storage technologies throughout 2019')
RES4.set_xlabel('Date')
RES4.set_ylabel('Generation [MW]')

# Duration curves
Dur_onwind = network.generators_t.p['onwind']/network.generators.p_nom_opt['onwind']
# Dur_offwind = network.generators_t.p['offwind']/network.generators.p_nom_opt['offwind']
Dur_solar = network.generators_t.p['solar']/network.generators.p_nom_opt['solar']
Dur_CHP = network.generators_t.p['CHP']/network.generators.p_nom_opt['CHP']
# Dur_OCGT = network.generators_t.p['OCGT']/network.generators.p_nom_opt['OCGT']
Dur_nuc = network.generators_t.p['nuc']/network.generators.p_nom_opt['nuc']

Dur_onwind = Dur_onwind.sort_values(ascending=False).reset_index(drop=True)
# Dur_offwind = Dur_offwind.sort_values(ascending=False).reset_index(drop=True)
Dur_solar = Dur_solar.sort_values(ascending=False).reset_index(drop=True)
Dur_CHP = Dur_CHP.sort_values(ascending=False).reset_index(drop=True)
# Dur_OCGT = Dur_OCGT.sort_values(ascending=False).reset_index(drop=True)
Dur_nuc = Dur_nuc.sort_values(ascending=False).reset_index(drop=True)




fig5, RES5 = plt.subplots()
RES5.plot(Dur_onwind, color = 'blue',label = 'Onshore wind')
# RES5.plot(Dur_offwind, color='cyan', label='Offshore wind')
RES5.plot(Dur_solar, color='orange', label='Solar')
RES5.plot(Dur_CHP, color='red', label='CHP')
# RES5.plot(Dur_OCGT, color='brown', label='Gas (OCGT)')
RES5.plot(Dur_nuc, color='green', label='Nuclear')

RES5.legend(fancybox=True,shadow=True,loc='best')
RES5.set_title('Duration curves for 2019')
RES5.set_xlabel('[Hours]')
RES5.set_ylabel('Normalised generation')

# %% Prints
## System 1 (DK-1 only)
print("\nSystem:")
# Print total cost
print("\nTotal cost:\n",network.objective/network.loads_t.p.sum(),"\n[€/MWh]")

# Print optimal capacity for every generator
print("\nOptimal capacity for every generator:\n",
      network.generators.p_nom_opt,"\n[MW]")




# Print optimal capacity for link
print("\nOptimal capacity for the link to the storage units:\n",
      network.links.p_nom_opt,"\n[MW]")
# %%
