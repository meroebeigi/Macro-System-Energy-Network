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
    

#network.add("GlobalConstraint",
#                "co2_limit_2019",
#                type = "primary_energy",
#                carrier_attribute="co2_emissions",
#                sense="<=",
#                constant=0)
# network.lopf(network.snapshots,
#               pyomo = False,
#               solver_name='gurobi')
#network.optimize(solver_name = 'gurobi')


   
   
    # Function to run optimization and plot results with electricity price on secondary axis
def run_optimization_and_plot(network, co2_limit):
    network.add("GlobalConstraint", "co2_limit", type="primary_energy",
                carrier_attribute="co2_emissions", sense="<=", constant=co2_limit)
    network.lopf(network.snapshots, pyomo=False, solver_name='gurobi')

    # Collect results
    electricity_price = network.objective / network.loads_t.p.sum()  # [€/MWh]
    optimal_capacities = network.generators.p_nom_opt  # [MW]

    # Define colors for each technology for the plot
    colors = {'onwind': 'blue', 'solar': 'orange', 'CHP': 'green', 'nuc': 'red'}
    
    # Plotting capacities
    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax2 = ax1.twinx()  # instantiate a second axes that shares the same x-axis
    
    ax1.bar(optimal_capacities.index, optimal_capacities.values, color=[colors.get(tech, 'grey') for tech in optimal_capacities.index])
    ax1.set_xlabel('Generator Type')
    ax1.set_ylabel('Optimal Capacity (MW)')
    ax1.set_title(f'Optimal Generator Capacities and Electricity Price under CO2 Limit of {co2_limit} tonnes')
    
    # Plot electricity price on the secondary axis
    ax2.plot(optimal_capacities.index, [electricity_price]*len(optimal_capacities), color='purple', marker='o')
    ax2.set_ylabel('Electricity Price (€/MWh)', color='purple')
    ax2.tick_params(axis='y', labelcolor='purple')

    fig.tight_layout()  # to ensure the right y-label is not clipped
    plt.xticks(rotation=45)
    plt.show()

    # Remove the CO2 constraint for the next run
    network.remove("GlobalConstraint", "co2_limit")


# Run optimization and plot for the second CO2 limit
co2_lim2 = 345920000
run_optimization_and_plot(network, co2_lim2)# %% Plotting effect of CO2 limits# Example: 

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
RES1.set_xlabel('CO2-constraint [Tonnes of CO2]')
RES1.set_ylabel('Installed capacity [MW]')
RES1.set_title('Sensitivity to CO2 constraints - smaller range')
RES1.invert_xaxis()
RES1b.plot(df1['CO2_limit'],Res_price_plot, color='black', label='Price')
RES1b.legend(fancybox=True, shadow=True, loc='lower left')
RES1b.set_xlabel('CO2-constraint [Tonnes of CO2]')
RES1b.set_ylabel('Electricity price [€]')
# %% Prints
#print("\nelectricity prices:\n","Electricity:",
#      network.objective/network.loads_t.p["load"].sum(),"\n[€/MWh]")


# Print optimal capacity for every generator
#print("\nOptimal capacity for every generator:\n",
#      network.generators.p_nom_opt,"\n[MW]")

# Print optimal capacity for link
#print("\nOptimal capacity for the links:\n",
#      network.links.p_nom_opt,"\n[MW]")"""