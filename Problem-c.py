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
    
def Average(lst):
    return sum(lst)/len(lst)
def StdDev(lst):
    var = sum([((x-Average(lst))**2) for x in lst])/len(lst)
    res = var**0.5
    return res

def import_data(dataset):
    """Import datasets from .csv files"""
    df = pd.read_csv(dataset,sep=',',index_col='utc_timestamp',skipfooter = 23)
    df = df.drop(labels = '2014-12-31T23:00:00Z')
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
FOM_hydr = 0.01         # [%/a] https://arxiv.org/pdf/1906.06936.pdf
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
n_hydr = 80     # [years] https://arxiv.org/pdf/1906.06936.pdf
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
eta_OCGT = 0.39 # https://arxiv.org/pdf/1906.06936.pdf
eta_CHP = 0.47  # https://arxiv.org/pdf/1906.06936.pdf
eta_nuc = 0.36  # https://energy.ec.europa.eu/system/files/2020-10/final_report_levelised_costs_0.pdf

# %% Importing data
df_load, df_solar_cap, df_solar_gen, df_offwind_cap, df_offwind_gen, df_onwind_cap, df_onwind_gen = import_data('interannual1.csv')
# https://data.open-power-system-data.org/time_series/



# %% Set up network loop
# Series of years:
years = ['2015', '2016', '2017', '2018', '2019']
Res_Eprice = []
Res_Cap =[]

for i in range(len(years)):
    network = pypsa.Network()
    hours = pd.date_range(years[i]+'-01-01T00:00Z',years[i]+'-12-31T23:00Z', freq='H')
    network.set_snapshots(hours)
    
    network.add("Bus","electricity bus")

    # Add load to the bus
    network.add("Load",
                "load", 
                bus="electricity bus", 
                p_set=df_load[years[i]])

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
    CF_onwind = df_onwind_gen[years[i]]/df_onwind_cap[years[i]]
    network.add("Generator",
                "onwind",
                bus="electricity bus",
                p_nom_extendable=True,
                carrier="wind",
                capital_cost = capital_cost_onwind,
                marginal_cost = 0,
                p_max_pu=CF_onwind)

    # # Add offshore wind generator
    # capital_cost_offwind = annuity(n_offwind,dr)*c0_offwind*(1+FOM_offwind)
    # CF_offwind = df_offwind_gen[years[i]]/df_offwind_cap[years[i]]
    # network.add("Generator",
    #             "offwind",
    #             bus="electricity bus",
    #             p_nom_extendable=True,
    #             carrier="wind",
    #             capital_cost = capital_cost_offwind,
    #             marginal_cost = 0,
    #             p_max_pu=CF_offwind)

    # Add utility scale solar plants
    capital_cost_solar = annuity(n_solar,dr)*c0_solar*(1+FOM_solar)
    CF_solar = df_solar_gen[years[i]]/df_solar_cap[years[i]]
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
     # %% Solving the problem using Gurobi
    network.lopf(network.snapshots, 
                 pyomo=False,
                 solver_name='gurobi')
    
    Res_Eprice.append(network.objective/network.loads_t.p.sum())    # [€/MWh]
    Cap = network.generators.p_nom_opt.tolist()
    Res_Cap.append(Cap) # [MW]
    



# %% Plots
# For each year
Res_Cap_onwind = []
# Res_Cap_offwind = []
Res_Cap_solar = []
# Res_Cap_OCGT = []
Res_Cap_CHP = []
Res_Cap_nuc = []
Res_price_plot = []
i=0

for i in range(len(years)):
    if i < len(Res_Cap):
        Res_Cap_onwind.append(Res_Cap[i][0])
        Res_Cap_solar.append(Res_Cap[i][1])
        # Res_Cap_OCGT.append(Res_Cap[i][2])
        Res_Cap_CHP.append(Res_Cap[i][2])
        Res_Cap_nuc.append(Res_Cap[i][3])
        Res_price_plot.append(Res_Eprice[i][0])
    else:
        print(f"No data available for year index: {i}")
#for i in range(len(years)):
#    Res_Cap_onwind.append(Res_Cap[i][0])
#    # Res_Cap_offwind.append(Res_Cap[i][1])
#    Res_Cap_solar.append(Res_Cap[i][1])
#    # Res_Cap_OCGT.append(Res_Cap[i][2])
#    Res_Cap_CHP.append(Res_Cap[i][2])
#    Res_Cap_nuc.append(Res_Cap[i][3])
#    Res_price_plot.append(Res_Eprice[i][0])

year = [int(i) for i in years]
data = {'year': year,
       'onwind': Res_Cap_onwind,
       # 'offwind': Res_Cap_offwind,
       'solar': Res_Cap_solar,
       # 'OCGT': Res_Cap_OCGT,
       'CHP': Res_Cap_CHP,
       'nuc':Res_Cap_nuc}
df = pd.DataFrame(data)

df['nuc_CHP']=df['nuc']+df['CHP']
# df['nuc_CHP']=df['nuc_CHP']+df['OCGT']
df['nuc_CHP_solar']=df['nuc_CHP']+df['solar']
df['nuc_CHP_solar_onwind']=df['nuc_CHP_solar']+df['onwind']
# df['nuc_CHP_OCGT_solar_offwind_onwind']=df['nuc_CHP_OCGT_solar_offwind']+df['onwind']

fig1, RES1 = plt.subplots()
RES1b = RES1.twinx()
RES1.plot(df['year'],df['nuc'], color='green', label='Nuclear')
RES1.plot(df['year'],df['nuc_CHP'], color='red', label='CHP')
# RES1.plot(df['year'],df['nuc_CHP_OCGT'], color='red', label='OCGT')
RES1.plot(df['year'],df['nuc_CHP_solar'], color='orange', label='Solar')
RES1.plot(df['year'],df['nuc_CHP_solar_onwind'], color='blue', label='Onshore wind')
# RES1.plot(df['year'],df['nuc_CHP_OCGT_solar_offwind_onwind'], color='blue', label='Onshore wind')
# RES1.fill_between(df['year'],df['nuc_CHP_OCGT_solar_offwind'],df['nuc_CHP_OCGT_solar_offwind_onwind'],color = 'blue')
RES1.fill_between(df['year'],df['nuc_CHP_solar'],df['nuc_CHP_solar_onwind'],color = 'blue')
RES1.fill_between(df['year'],df['nuc_CHP'],df['nuc_CHP_solar'],color = 'orange')
# RES1.fill_between(df['year'],df['nuc_CHP'],df['nuc_CHP_OCGT'],color = 'red')
RES1.fill_between(df['year'],df['nuc'],df['nuc_CHP'],color = 'red')
RES1.fill_between(df['year'],df['nuc'],0,color = 'green')
RES1.set_xlabel('Year')
RES1.set_ylabel('Installed capacity [MW]')
RES1.set_title('Sensitivity to interannual variability')
RES1.xaxis.set_major_locator(plt.MaxNLocator(5))
RES1.legend(fancybox=True, shadow=True, loc='best')
RES1b.plot(df['year'],Res_price_plot, color='black', label='Price')
RES1b.legend(fancybox=True, shadow=True, loc='best')
RES1b.set_ylabel('Electricity price [€]')

# Variation
X_label = ['Onshore wind','Solar','CHP','Nuclear']
default_x_ticks = range(len(df['year']))
fig1, RES1 = plt.subplots()
#RES1.scatter(X_label,df.mean()[1:7], color='black', label='Means')
RES1.errorbar(X_label,df.mean()[1:5]/1000, yerr = df.std()[1:5]/1000,fmt='o')
RES1.set_ylabel('Installed capacity [GW]')
RES1.set_xlabel('Technology')

# Combined
fig1, RES1 = plt.subplots(1,2,figsize=(14,4))
# RES1b[0] = RES1[0].twinx()
RES1b = np.array([a.twinx() for a in RES1.ravel()])#.reshape(RES1)
RES1[0].plot(df['year'],df['nuc'], color='green', label='Nuclear')
RES1[0].plot(df['year'],df['nuc_CHP'], color='red', label='CHP')
# RES1.plot(df['year'],df['nuc_CHP_OCGT'], color='red', label='OCGT')
RES1[0].plot(df['year'],df['nuc_CHP_solar'], color='orange', label='Solar')
RES1[0].plot(df['year'],df['nuc_CHP_solar_onwind'], color='blue', label='Onshore wind')
# RES1.plot(df['year'],df['nuc_CHP_OCGT_solar_offwind_onwind'], color='blue', label='Onshore wind')
# RES1.fill_between(df['year'],df['nuc_CHP_OCGT_solar_offwind'],df['nuc_CHP_OCGT_solar_offwind_onwind'],color = 'blue')
RES1[0].fill_between(df['year'],df['nuc_CHP_solar'],df['nuc_CHP_solar_onwind'],color = 'blue')
RES1[0].fill_between(df['year'],df['nuc_CHP'],df['nuc_CHP_solar'],color = 'orange')
# RES1.fill_between(df['year'],df['nuc_CHP'],df['nuc_CHP_OCGT'],color = 'red')
RES1[0].fill_between(df['year'],df['nuc'],df['nuc_CHP'],color = 'red')
RES1[0].fill_between(df['year'],df['nuc'],0,color = 'green')
RES1[0].set_xlabel('[Year]')
RES1[0].set_ylabel('Installed capacity [MW]')
# RES1[0].set_title('Sensitivity to interannual variability')
RES1[0].xaxis.set_major_locator(plt.MaxNLocator(5))
RES1[0].legend(fancybox=True, shadow=True, loc='best')
RES1b[0].plot(df['year'],Res_price_plot, color='black', label='Price')
RES1b[0].legend(fancybox=True, shadow=True, loc='best')
# RES1b[0].set_ylabel('Electricity price [€/]')

RES1[1].errorbar(X_label,df.mean()[1:5], yerr = df.std()[1:5],fmt='o')
# RES1[1].set_ylabel('Installed capacity [GW]')
RES1[1].set_xlabel('Technology')
RES1b[1].errorbar('Price',Average(Res_price_plot),yerr = StdDev(Res_price_plot),fmt='o')
RES1b[1].set_ylabel('Electricity price [€/MWh]')
RES1b[1].set_ylim([0,50])
fig1.suptitle("Sensitivity to interannual variability")


# %%
