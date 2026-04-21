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
c0_ROR = 3000000        # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_OCGT = 560000        # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_CHP = 600000         # [€/MW] https://arxiv.org/pdf/1906.06936.pdf
c0_GB = 63000           # [€/MW] https://arxiv.org/pdf/1906.06936.pdf assumes centralised gas boilers
c0_HP = 933000          # [€/MW] https://arxiv.org/pdf/1906.06936.pdf assumes centralised heat pumps
c0_nuc = 5250000        # [€/MW] https://energy.ec.europa.eu/system/files/2020-10/final_report_levelised_costs_0.pdf for america, not UK. Assumed to be similar enough

# FOM - Fixed Operation and Maintenance
FOM_onwind = 0.033      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_offwind = 0.03      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_solar = 0.03        # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_hydr = 0.01         # [%/a] https://arxiv.org/pdf/1906.06936.pdf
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
n_hydr = 80     # [years] https://arxiv.org/pdf/1906.06936.pdf 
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
eta_OCGT = 0.39 # https://arxiv.org/pdf/1906.06936.pdf
eta_CHP = 0.47  # https://arxiv.org/pdf/1906.06936.pdf
eta_nuc = 0.36  # https://energy.ec.europa.eu/system/files/2020-10/final_report_levelised_costs_0.pdf

# CO2 limits
co2_lim_1990 = 561770000   # [tonne] https://www.macrotrends.net/countries/GBR/united-kingdom/carbon-co2-emissions
co2_lim_2019 =345920000  # [tonne] https://www.macrotrends.net/countries/GBR/united-kingdom/carbon-co2-emissions

# Roughly 24 % stems from electricity production https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1064923/2021-provisional-emissions-statistics-report.pdf
co2_lim_1990 = co2_lim_1990*0.24    # [tonne] 
co2_lim_2019 = co2_lim_2019*0.24    # [tonne]
#co2_lim_range = [0]
co2_lim_range = [1*10**7,0.5*10**7,5]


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
#network.add("Carrier","hydro")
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

# Add offshore wind generator
"""capital_cost_offwind = annuity(n_offwind,dr)*c0_offwind*(1+FOM_offwind)
CF_offwind = df_offwind_gen/df_offwind_cap
network.add("Generator",
            "offwind",
            bus="electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_offwind,
            marginal_cost = 0,
            p_max_pu=CF_offwind)"""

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


# # Add OCGT (Open Cycle Gas Turbine) generator
# capital_cost_OCGT = annuity(n_OCGT,dr)*c0_OCGT*(1+FOM_OCGT) # in €/MW
# marginal_cost_OCGT = c_gas/eta_OCGT # in €/MWh_el
# network.add("Generator",
#             "OCGT",
#             bus="electricity bus",
#             p_nom_extendable=True,
#             carrier="gas",
#             #p_nom_max=1000,
#             capital_cost = capital_cost_OCGT,
#             marginal_cost = marginal_cost_OCGT)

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

co2_limit3=345920000 #tonCO2
network.add("GlobalConstraint",
            "co2_limit3",
            type="primary_energy",
            carrier_attribute="co2_emissions",
            sense="<=",
            constant=co2_limit3)
network.optimize(solver_name='gurobi')
network.generators.p_nom_opt #in MW
# Calculate the electricity price (€/MWh)
electricity_price = network.objective / network.loads_t.p['load'].sum()
plt.plot(network.loads_t.p['load'][0:96], color='black', label='demand')
plt.plot(network.generators_t.p['onwind'][0:96], color='blue', label='onshore wind')
plt.plot(network.generators_t.p['solar'][0:96], color='orange', label='solar')
plt.plot(network.generators_t.p['CHP'][0:96], color='brown', label='CHP')
plt.plot(network.generators_t.p['nuc'][0:96], color='yellow', label='nuc')
# Adding Y-axis label
plt.ylabel('Optimal Capacity (MW)')

# Formatting X-axis as dates
plt.gca().xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%Y-%m-%d'))
plt.gca().xaxis.set_major_locator(plt.matplotlib.dates.DayLocator())

# Rotate date labels for better readability
plt.xticks(rotation=45)

# Adding legend
plt.legend(fancybox=True, shadow=True, loc='best')
# Adding the electricity price as text on the plot
plt.figtext(0.5, 0.01, f"Average Electricity Price: €{electricity_price:.2f}/MWh", ha="center", fontsize=12, bbox={"facecolor":"orange", "alpha":0.5, "pad":5})

plt.tight_layout()
plt.show()

print("\nelectricity prices:\n","Electricity:",
      network.objective/network.loads_t.p["load"].sum(),"\n[€/MWh]")


# Print optimal capacity for every generator
print("\nOptimal capacity for every generator:\n",
      network.generators.p_nom_opt,"\n[MW]")



labels = ['onshore wind', 'solar', 'CHP', 'nuc' ]
sizes = [network.generators_t.p['onwind'].sum(),
         network.generators_t.p['solar'].sum(),
         network.generators_t.p['CHP'].sum(),
         network.generators_t.p['nuc'].sum()]

colors = ['blue', 'orange', 'brown','yellow']

plt.pie(sizes, 
        colors=colors, 
        labels=labels, 
        wedgeprops={'linewidth':0},autopct='%.3f%%')
plt.axis('equal')

plt.title('Electricity mix', y=1.07)
# %% Run simulation with CO2 constraints
Res_Eprice = []
Res_Cap =[]
i = 0
#for i in range(len(co2_lim_range)):
     # add CO2 constraint
#     print(i)
#     co2_lim = co2_lim_range[i]
#     print(co2_lim)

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
    Res_Cap.append(Cap) # [MW]
    network.remove("GlobalConstraint",
                   "co2_limit")
 # %% Plotting effect of CO2 limits
Res_Cap_onwind = []
#Res_Cap_offwind = []
Res_Cap_solar = []
# Res_Cap_OCGT = []
Res_Cap_CHP = []
Res_Cap_nuc = []
Res_price_plot = []
i=0
for i in range(len(co2_lim_range)):
    Res_Cap_onwind.append(Res_Cap[i][0])
    #Res_Cap_offwind.append(Res_Cap[i][1])
    Res_Cap_solar.append(Res_Cap[i][1])
    # Res_Cap_OCGT.append(Res_Cap[i][2])
    Res_Cap_CHP.append(Res_Cap[i][2])
    Res_Cap_nuc.append(Res_Cap[i][3])
    Res_price_plot.append(Res_Eprice[i][0])
    print(i)
data = {'CO2_limit': co2_lim_range,
       'onwind': Res_Cap_onwind,
       #'offwind': Res_Cap_offwind,
       'solar': Res_Cap_solar,
       # 'OCGT': Res_Cap_OCGT,
       'CHP': Res_Cap_CHP,
       'nuc':Res_Cap_nuc}
df1= pd.DataFrame(data)
df1['CO2_limit'] = df1['CO2_limit']/1000

df1['nuc_CHP']=df1['nuc']+df1['CHP']
# df2['nuc_CHP_OCGT']=df2['nuc_CHP']+df2['OCGT']
df1['nuc_CHP_solar']=df1['nuc_CHP']+df1['solar']
df1['nuc_CHP_solar_onwind']=df1['nuc_CHP_solar']+df1['onwind']
#df1['nuc_CHP_OCGT_solar_offwind_onwind']=df['nuc_CHP_OCGT_solar_offwind']+df['onwind']

fig1, RES1 = plt.subplots()
RES1b = RES1.twinx()
RES1.plot(df1['CO2_limit'],df1['nuc'], color='green', label='Nuclear')
RES1.plot(df1['CO2_limit'],df1['nuc_CHP'], color='red', label='CHP')
# RES1.plot(df2['CO2_limit'],df2['nuc_CHP_OCGT'], color='red', label='OCGT')
RES1.plot(df1['CO2_limit'],df1['nuc_CHP_solar'], color='orange', label='Solar')
RES1.plot(df1['CO2_limit'],df1['nuc_CHP_solar_onwind'], color='blue', label='Onshore wind')
# RES1.plot(df['CO2_limit'],df['nuc_CHP_OCGT_solar_offwind_onwind'], color='blue', label='Onshore wind')
# RES1.fill_between(df['CO2_limit'],df['nuc_CHP_OCGT_solar_offwind'],df['nuc_CHP_OCGT_solar_offwind_onwind'],color = 'blue')
#RES1.fill_between(df1['CO2_limit'],df1['nuc_CHP_solar'],df1['nuc_CHP_solar_onwind'],color = 'blue')
#RES1.fill_between(df1['CO2_limit'],df1['nuc_CHP'],df1['nuc_CHP_solar'],color = 'orange')
# RES1.fill_between(df2['CO2_limit'],df2['nuc_CHP'],df2['nuc_CHP_OCGT'],color = 'red')
#RES1.fill_between(df1['CO2_limit'],df1['nuc'],df1['nuc_CHP'],color = 'red')
#RES1.fill_between(df1['CO2_limit'],df1['nuc'],0,color = 'green')
RES1.legend(fancybox=True, shadow=True, loc='upper left')
RES1.set_xlabel('CO2-constraint [kTonnes of CO2]')
RES1.set_ylabel('Installed capacity [MW]')
RES1.set_title('Sensitivity to CO2 constraints ')
RES1.invert_xaxis()
RES1b.plot(df1['CO2_limit'],Res_price_plot, color='black', label='Price')
RES1b.legend(fancybox=True, shadow=True, loc='lower left')
RES1b.set_xlabel('CO2-constraint [kTons of CO2]')
RES1b.set_ylabel('Electricity price [€]')

print("\nelectricity prices:\n","Electricity:",
      network.objective/network.loads_t.p["load"].sum(),"\n[€/MWh]")


# Print optimal capacity for every generator
print("\nOptimal capacity for every generator:\n",
      network.generators.p_nom_opt,"\n[MW]")
# %%
