# %% Importing packages
import pypsa
import pandas as pd
import matplotlib.pyplot as plt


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
c0_HVDC = 400           # [€/MWkm] https://arxiv.org/pdf/1906.06936.pdf

# FOM - Fixed Operation and Maintenance
FOM_onwind = 0.033      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_offwind = 0.03      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_solar = 0.03        # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_hydro = 0.01        # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_bat = 0             # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_bat_inv = 0.03      # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_ROR = 0.02          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_OCGT = 0.033        # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_CHP = 0.03          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_GB = 0.015          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_HP = 0.035          # [%/a] https://arxiv.org/pdf/1906.06936.pdf
FOM_nuc = 117730/c0_nuc # [%/a] https://www.statista.com/statistics/519144/power-plant-operation-and-maintenance-costs-in-the-us-by-technology/
FOM_HVDC = 0.02         # [%/a] https://arxiv.org/pdf/1906.06936.pdf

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
n_HVDC = 40     # [years] https://arxiv.org/pdf/1906.06936.pdf 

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
eta_GB = 0.9            # https://arxiv.org/pdf/1906.06936.pdf
eta_HP = 3.5            # https://arxiv.org/pdf/1906.06936.pdf

# Stand-by losses
SL_bat = 0.001/24       # https://ens.dk/sites/ens.dk/files/Analyser/technology_data_catalogue_for_energy_storage.pdf            

# Energy capacities
cap_hydro= pd.Series()
# cap_hydro['UK'] = 600           # [MW] https://utilityweek.co.uk/inside-1bn-pumped-hydro-plans-to-more-than-double-britains-electricity-storage/
cap_hydro['UK'] = 360+400+300+1800     # [MW] https://www.withouthotair.com/c26/page_191.shtml https://utilityweek.co.uk/inside-1bn-pumped-hydro-plans-to-more-than-double-britains-electricity-storage/
cap_e_hydro = 1300+10000+6300+9100  # [MWh] https://www.withouthotair.com/c26/page_191.shtml
cap_hydro['Fra'] = 5837         # [MW] https://www.hydropower.org/country-profiles/france
cap_hydro['ROI'] = 292          # [MW] https://esb.ie/what-we-do/generation-and-trading/generation-asset-map#turlough-hill
cap_hydro['Bel'] = 1080         # [MW] https://corporate.engie.be/en/energy/water/coo-pumped-storage-power-station
cap_hydro['Nor'] = 1439         # [MW] https://www.hydropower.org/region-profiles/europe
cap_hydro_Nor = 33055           # [MW] https://energifaktanorge.no/en/norsk-energiforsyning/kraftproduksjon/
cap_solar = pd.Series()
cap_solar['Fra'] = 10575       # [MW] https://www.eurobserv-er.org/barometre-photovoltaique-2020/
cap_solar['Net'] = 7226        # [MW] https://opendata.cbs.nl/#/CBS/nl/dataset/82610NED/table?dl=4CBC3
cap_solar['Bel'] = 3887        # [MW] https://taiyangnews.info/markets/900-mw-new-solar-installed-in-belgium-in-2020/
cap_wind = pd.Series()
cap_wind['Fra'] = 16260        # [MW] https://www.statista.com/statistics/1074682/capacity-production-energy-wind-france/
cap_wind['ROI'] = 4100         # [MW] https://windenergyireland.com/latest-news/3146-annual-report-reveals-record-levels-of-wind-power-in-2019
cap_wind['Net'] = 3527         # [MW] https://www.clo.nl/indicatoren/nl0386-windvermogen-in-nederland
cap_wind['Bel'] = 2278         # [MW] https://energiecommune.be/
cap_wind['Nor'] = 4649          # [MW] https://iea-wind.org/about-iea-wind-tcp/members/norway/
cap_IFA = 2000                  # [MW] https://ifa1interconnector.com/ifa/
cap_North_South = 1500          # [MW] https://www.eirgridgroup.com/site-files/library/EirGrid/North-South-Interconnector-Answering-Your-Questions-(Download).pdf
cap_BritNed = 1000              # [MW] https://www.4coffshore.com/transmission/interconnector-britned-icid19.html
cap_NemoLink = 1000             # [MW] https://www.ofgem.gov.uk/sites/default/files/docs/2019/01/nemo_link_charging_methodology_statement.pdf
cap_NSL = 1400                  # [MW] https://www.nationalgrid.com/national-grid-ventures/interconnectors-connecting-cleaner-future/north-sea-link
cap_IFB = 6000                  # [MW] https://energynews.pro/en/france-and-belgium-will-be-able-to-exchange-more-electricity-this-winter/
cap_NorNed = 700                # [MW] https://www.tennet.eu/projects/norned
cap_Cobra = 700                 # [MW] https://iea.blob.core.windows.net/assets/a4ca843e-5566-4a36-bdd3-186901beaaa9/20210207_indonesien_interconnector_final.pdf
cap_Skagerrak = 700             # [MW] https://iea.blob.core.windows.net/assets/a4ca843e-5566-4a36-bdd3-186901beaaa9/20210207_indonesien_interconnector_final.pdf
cap_Viking = 1400                # [MW] https://www.power-technology.com/projects/viking-link-interconnector-project-denmark-uk/

# Link lengths
L_IFA = 70          # [km] https://ifa1interconnector.com/ifa/
L_North_South = 40  # [km] https://www.eirgridgroup.com/site-files/library/EirGrid/North-South-Interconnector-Answering-Your-Questions-(Download).pdf
L_BritNed = 260     # [km] https://www.britned.com/knowledge-base/britned-basics/learn-more/
L_NemoLink = 141.5  # [km] https://global-sei.com/company/press/2018/12/prs106.html
L_NSL = 730         # [km] https://www.power-technology.com/projects/north-sea-link-nsl/
L_IFB = 45          # [km] https://energynews.pro/en/france-and-belgium-will-be-able-to-exchange-more-electricity-this-winter/
L_NorNed = 580      # [km] https://www.tennet.eu/projects/norned
L_Cobra = 325       # [km] https://iea.blob.core.windows.net/assets/a4ca843e-5566-4a36-bdd3-186901beaaa9/20210207_indonesien_interconnector_final.pdf
L_Skagerrak = 212   # [km] https://iea.blob.core.windows.net/assets/a4ca843e-5566-4a36-bdd3-186901beaaa9/20210207_indonesien_interconnector_final.pdf
L_Viking = 767      # [km] https://www.power-technology.com/projects/viking-link-interconnector-project-denmark-uk/

# %% Importing data
# df_load, df_solar_cap, df_solar_gen, df_offwind_cap, df_offwind_gen, df_onwind_cap, df_onwind_gen = import_data('time_series_60min_singleindex_filtered.csv')
# https://data.open-power-system-data.org/time_series/

# Countries connected:
    # France (IFA)
    # Ireland (North-South)
    # Netherlands (BritNed)
    # Belgium (NemoLink)
    # Norway (NSL)

# Resources in each country
# UK:
    # Onshore wind
    # Solar
    # OCGT
    # CHP
    # Nuclear
    # Hydro
    # Batteries

# France: https://www.rte-france.com/en/eco2mix/power-generation-energy-source
    # Nuclear
    # OCGT
    # CHP
    # Onshore wind
    # Solar
    # Hydro
    # Batteries
    
# Ireland: https://www.seai.ie/data-and-insights/seai-statistics/key-statistics/electricity/
    # OCGT
    # CHP
    # Onshore wind
    # Hydro
    # Batteries

# Netherlands: https://www.worldometers.info/electricity/netherlands-electricity/
    # OCGT
    # CHP
    # Onshore wind
    # Solar
    # Nuclear
    # Batteries

# Belgium: https://www.statista.com/statistics/1234898/belgium-distribution-of-electricity-production-by-source/
    # Nuclear
    # OCGT
    # CHP
    # Onshore wind
    # Solar
    # Hydro
    # Batteries
    
# Norway: https://energifaktanorge.no/en/norsk-energiforsyning/kraftproduksjon/
    # Hydropower
    # Onshore wind
    # Hydro
    # Batteries

# Denmark:
    # Onshore wind
    # Solar
    # OCGt
    # CHP
    # Batteries


# %% Initialise network
network = pypsa.Network()
hours_in_2019 = pd.date_range('2019-01-01T00:00Z','2019-12-31T23:00Z', freq='H')
network.set_snapshots(hours_in_2019)

# Main busses
nodes_names = pd.Series(['UK','Fra','ROI','Net','Bel','Nor','Den']).values
nodes_load = pd.Series(['GB_UKM_load_actual_entsoe_transparency',
                        'FR_load_actual_entsoe_transparency',
                        'IE_load_actual_entsoe_transparency',
                        'NL_load_actual_entsoe_transparency',
                        'BE_load_actual_entsoe_transparency',
                        'NO_load_actual_entsoe_transparency',
                        'DK_load_actual_entsoe_transparency'])


# Adding busses
network.add("Bus","UK electricity bus")
network.add("Bus","Fra electricity bus")
network.add("Bus","ROI electricity bus")
network.add("Bus","Net electricity bus")
network.add("Bus","Bel electricity bus")
network.add("Bus","Nor electricity bus")
network.add("Bus","Den electricity bus")
network.madd("Bus",nodes_names+" heat bus")

## Load data
df = pd.read_csv('UKFraROINetBelNorDen.csv',sep=',',index_col='utc_timestamp',skipfooter = 23)
df.index = pd.to_datetime(df.index)
df = df.drop(labels = '2018-12-31T23:00:00Z')
df = df.bfill()
df = df.ffill()

# Heat demand
dfhd = pd.read_csv('heat_demand.csv',sep=";",index_col='utc_time') # For 2015, but assumed to be equal to 2019
dfhd.index = pd.to_datetime(df.index)
heat_names =  ['GBR','FRA','IRL','NLD','BEL','NOR','DNK']

# Add loads to the busses
network.add("Load",
            "UK load", 
            bus="UK electricity bus", 
            p_set=df[nodes_load[0]])
network.add("Load",
            "Fra load", 
            bus="Fra electricity bus", 
            p_set=df[nodes_load[1]])
network.add("Load",
            "ROI load", 
            bus="ROI electricity bus", 
            p_set=df[nodes_load[2]])
network.add("Load",
            "Net load", 
            bus="Net electricity bus", 
            p_set=df[nodes_load[3]])
network.add("Load",
            "Bel load", 
            bus="Bel electricity bus", 
            p_set=df[nodes_load[4]])
network.add("Load",
            "Nor load", 
            bus="Nor electricity bus", 
            p_set=df[nodes_load[5]])
network.add("Load",
            "Den load",
            bus = "Den electricity bus",
            p_set = df[nodes_load[6]])

dfhd[nodes_names+" heat load"] = dfhd[heat_names]
# Heat load
network.madd("Load",
             nodes_names+" heat load",
             bus = nodes_names+" heat bus",
             p_set =dfhd[nodes_names+" heat load"])

# Add carriers to the network
network.add("Carrier","wind")
network.add("Carrier","solar")
network.add("Carrier","hydro")
network.add("Carrier","battery")
network.add("Carrier","gas",co2_emissions = 0.19)
network.add("Carrier","nuc")

## Interconnections
network.add("Link",
            'UK - Fra (IFA)',
            bus0 = "UK electricity bus",
            bus1 = "Fra electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_IFA,
            p_min_pi = -1,
            length = L_IFA,
            capital_cost = c0_HVDC*L_IFA*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'UK - ROI (North-South)',
            bus0 = "UK electricity bus",
            bus1 = "ROI electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_North_South,
            p_min_pi = -1,
            length = L_North_South,
            capital_cost = c0_HVDC* L_North_South*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'UK - Net (BritNed)',
            bus0 = "UK electricity bus",
            bus1 = "Net electricity bus",
           #p_nom_extendable = True,
            p_nom = cap_BritNed,
            p_min_pi = -1,
            length = L_BritNed,
            capital_cost = c0_HVDC*L_BritNed*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'UK - Bel (NemoLink)',
            bus0 = "UK electricity bus",
            bus1 = "Bel electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_NemoLink,
            p_min_pi = -1,
            length = L_NemoLink,
            capital_cost = c0_HVDC*L_NemoLink*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'UK - Nor (NSL)',
            bus0 = "UK electricity bus",
            bus1 = "Nor electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_NSL,
            p_min_pi = -1,
            length = L_NSL,
            capital_cost = c0_HVDC*L_NSL*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'Fra - Bel (IFB)',
            bus0 = "Fra electricity bus",
            bus1 = "Bel electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_IFB,
            p_min_pi = -1,
            length = L_IFB,
            capital_cost = c0_HVDC*L_IFB*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'Net - Nor (NorNed)',
            bus0 = "Net electricity bus",
            bus1 = "Nor electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_NorNed,
            p_min_pi = -1,
            length = L_NorNed,
            capital_cost = c0_HVDC*L_NorNed*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'Den - Net (Kobra)',
            bus0 = "Den electricity bus",
            bus1 = "Net electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_Cobra,
            p_min_pi = -1,
            length = L_Cobra,
            capital_cost = c0_HVDC*L_Cobra*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            'Den - Nor (Skagerrak)',
            bus0 = "Den electricity bus",
            bus1 = "Nor electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_Skagerrak,
            p_min_pi = -1,
            length = L_Skagerrak,
            capital_cost = c0_HVDC*L_Skagerrak*annuity(n_HVDC,dr)*(1+FOM_HVDC))
network.add("Link",
            "UK - Den (Viking)",
            bus0 = "UK electricity bus",
            bus1 = "Den electricity bus",
            p_nom_extendable = True,
            # p_nom = cap_Viking,
            p_min_pi = -1,
            length = L_Viking,
            capital_cost = c0_HVDC*L_Viking*annuity(n_HVDC,dr)*(1+FOM_HVDC))

# %% Electricity
# Saving capacity factors
cap_solar['UK'] = df['GB_UKM_solar_capacity']
cap_wind['UK'] = df['GB_UKM_wind_onshore_capacity']
cap_solar['Den'] = df['DK_solar_capacity']
cap_wind['Den'] = df['DK_wind_onshore_capacity']

CF_solar_UK = df['GB_UKM_solar_generation_actual']/cap_solar['UK']
CF_solar_Fra = df['FR_solar_generation_actual']/cap_solar['Fra']
CF_solar_Net = df['NL_solar_generation_actual']/cap_solar['Net']
CF_solar_Bel = df['BE_solar_generation_actual']/cap_solar['Bel']
CF_solar_Den = df['DK_solar_generation_actual']/cap_solar['Den']

CF_wind_UK = df['GB_UKM_wind_onshore_generation_actual']/cap_wind['UK']
CF_wind_Fra = df['FR_wind_onshore_generation_actual']/cap_wind['Fra']
CF_wind_ROI = df['IE_wind_onshore_generation_actual']/cap_wind['ROI']
CF_wind_Net = df['NL_wind_onshore_generation_actual']/cap_wind['Net']
CF_wind_Bel = df['BE_wind_onshore_generation_actual']/cap_wind['Bel']
CF_wind_Nor = df['NO_wind_onshore_generation_actual']/cap_wind['Nor']
CF_wind_Den = df['DK_wind_onshore_generation_actual']/cap_wind['Den']

CF_solar_UK = [x if x<1. else 1. for x in CF_solar_UK]
CF_solar_Fra = [x if x<1. else 1. for x in CF_solar_Fra]
CF_solar_Net = [x if x<1. else 1. for x in CF_solar_Net]
CF_solar_Bel = [x if x<1. else 1. for x in CF_solar_Bel]
CF_solar_Den = [x if x<1. else 1. for x in CF_solar_Den]


CF_wind_UK = [x if x<1. else 1. for x in CF_wind_UK]
CF_wind_Fra = [x if x<1. else 1. for x in CF_wind_Fra]
CF_wind_ROI = [x if x<1. else 1. for x in CF_wind_ROI]
CF_wind_Net = [x if x<1. else 1. for x in CF_wind_Net]
CF_wind_Bel = [x if x<1. else 1. for x in CF_wind_Bel]
CF_wind_Nor = [x if x<1. else 1. for x in CF_wind_Nor]
CF_wind_Den = [x if x<1. else 1. for x in CF_wind_Den]



# Add onshore wind generators
capital_cost_onwind = annuity(n_onwind,dr)*c0_onwind*(1+FOM_onwind)
network.add("Generator",
            "UK onwind",
            bus="UK electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_UK)
network.add("Generator",
            "Fra onwind",
            bus="Fra electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_Fra)
network.add("Generator",
            "ROI onwind",
            bus="ROI electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_ROI)
network.add("Generator",
            "Net onwind",
            bus="Net electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_Net)
network.add("Generator",
            "Bel onwind",
            bus="Bel electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_Bel)
network.add("Generator",
            "Nor onwind",
            bus="Nor electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_Nor)
network.add("Generator",
            "Den onwind",
            bus="Den electricity bus",
            p_nom_extendable=True,
            carrier="wind",
            capital_cost = capital_cost_onwind,
            marginal_cost = 0,
            p_max_pu=CF_wind_Den)


# Add utility scale solar plants
capital_cost_solar = annuity(n_solar,dr)*c0_solar*(1+FOM_solar)

network.add("Generator",
            "UK solar",
            bus="UK electricity bus",
            p_nom_extendable=True,
            carrier="solar",
            capital_cost =  capital_cost_solar,
            marginal_cost = 0,
            p_max_pu=CF_solar_UK)
network.add("Generator",
            "Fra solar",
            bus="Fra electricity bus",
            p_nom_extendable=True,
            carrier="solar",
            capital_cost =  capital_cost_solar,
            marginal_cost = 0,
            p_max_pu=CF_solar_Fra)
network.add("Generator",
            "Net solar",
            bus="Net electricity bus",
            p_nom_extendable=True,
            carrier="solar",
            capital_cost =  capital_cost_solar,
            marginal_cost = 0,
            p_max_pu=CF_solar_Net)
network.add("Generator",
            "Bel solar",
            bus="Bel electricity bus",
            p_nom_extendable=True,
            carrier="solar",
            capital_cost =  capital_cost_solar,
            marginal_cost = 0,
            p_max_pu=CF_solar_Bel)
network.add("Generator",
            "Den solar",
            bus="Den electricity bus",
            p_nom_extendable=True,
            carrier="solar",
            capital_cost =  capital_cost_solar,
            marginal_cost = 0,
            p_max_pu=CF_solar_Den)


# # Add OCGT (Open Cycle Gas Turbine) generator
# OCGT_names = pd.Series(['UK','Fra','ROI','Net','Bel','Den']).values
# capital_cost_OCGT = annuity(n_OCGT,dr)*c0_OCGT*(1+FOM_OCGT) # in €/MW
# marginal_cost_OCGT = c_gas/eta_OCGT # in €/MWh_el
# network.madd("Generator",
#             OCGT_names+" OCGT",
#             bus=OCGT_names+" electricity bus",
#             p_nom_extendable=True,
#             carrier="gas",
#             #p_nom_max=1000,
#             capital_cost = capital_cost_OCGT,
#             marginal_cost = marginal_cost_OCGT)

# Add CHP plants
CHP_names = pd.Series(['UK','Fra','ROI','Net','Bel','Den']).values
capital_cost_CHP = annuity(n_CHP,dr)*c0_CHP*(1+FOM_CHP) # in €/MW
marginal_cost_CHP = c_gas/eta_CHP # in €/MWh_el
network.madd("Generator",
            CHP_names+" CHP",
            bus=CHP_names+" electricity bus",
            p_nom_extendable=True,
            carrier="gas",
            #p_nom_max=1000,
            capital_cost = capital_cost_CHP,
            marginal_cost = marginal_cost_CHP)

# Add nuclear plants
nuc_names = pd.Series(['UK','Fra','Net','Bel']).values
capital_cost_nuc = annuity(n_nuc,dr)*c0_nuc*(1+FOM_nuc) # in €/MW
marginal_cost_nuc = c_nuc/eta_nuc # in €/MWh_el
network.madd("Generator",
            nuc_names+" nuc",
            bus=nuc_names+" electricity bus",
            p_nom_extendable=True,
            carrier="nuc",
            #p_nom_max=1000,
            capital_cost = capital_cost_nuc,
            marginal_cost = marginal_cost_nuc)

# Add hydropower in Norway
capital_cost_hydro = annuity(n_hydro,dr)*c0_hydro*(1+FOM_hydro)
network.add("Generator",
            "Nor hydropower",
            bus="Nor electricity bus",
            p_nom_extendable=False,
            carrier="hydro",
            p_nom_max=cap_hydro_Nor,
            capital_cost = capital_cost_hydro)

## Storage
# Pumped hydro storage
# hydro_names = pd.Series(['UK','Fra','ROI','Bel','Nor']).values
hydro_names = pd.Series(['UK']).values

network.add("Bus",
            "UK hydro bus",
            carrier = "hydro")
# Connect the store to the bus
network.add("Store",
            "UK PHS",
            bus = "UK hydro bus",
            #e_nom_extendable = True,
            e_nom = cap_e_hydro,
            e_cyclic = True,
            capital_cost = capital_cost_hydro)

# Add the link water pumping, which transport energy from electricity to hydro
# with 87 % efficiency (cost assumed to be included in hydro as I couldn't find any cost of conversion)
network.add("Link",
            "UK water pumping",
            bus0 = "UK electricity bus",
            bus1 = "UK hydro bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['UK'],
            efficiency = eta_hydro_in)

# Add link converting energy from the water into electricity
network.add("Link",
            "UK water to electricity",
            bus0 = "UK hydro bus",
            bus1 = "UK electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['UK'],
            efficiency = eta_hydro_out)

network.add("Bus",
            "Fra hydro bus",
            carrier = "hydro")
# Connect the store to the bus
network.add("Store",
            "Fra PHS",
            bus = "Fra hydro bus",
            #e_nom_extendable = True,
            e_nom = cap_hydro['Fra']*9.33,
            e_cyclic = True,
            capital_cost = capital_cost_hydro)

# Add the link water pumping, which transport energy from electricity to hydro
# with 87 % efficiency (cost assumed to be included in hydro as I couldn't find any cost of conversion)
network.add("Link",
            "Fra water pumping",
            bus0 = "Fra electricity bus",
            bus1 = "Fra hydro bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['Fra'],
            efficiency = eta_hydro_in)

# Add link converting energy from the water into electricity
network.add("Link",
            "Fra water to electricity",
            bus0 = "Fra hydro bus",
            bus1 = "Fra electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['Fra'],
            efficiency = eta_hydro_out)

network.add("Bus",
            "ROI hydro bus",
            carrier = "hydro")
# Connect the store to the bus
network.add("Store",
            "ROI PHS",
            bus = "ROI hydro bus",
            #e_nom_extendable = True,
            e_nom = cap_hydro['ROI']*9.33,
            e_cyclic = True,
            capital_cost = capital_cost_hydro)

# Add the link water pumping, which transport energy from electricity to hydro
# with 87 % efficiency (cost assumed to be included in hydro as I couldn't find any cost of conversion)
network.add("Link",
            "ROI water pumping",
            bus0 = "ROI electricity bus",
            bus1 = "ROI hydro bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['ROI'],
            efficiency = eta_hydro_in)

# Add link converting energy from the water into electricity
network.add("Link",
            "ROI water to electricity",
            bus0 = "ROI hydro bus",
            bus1 = "ROI electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['ROI'],
            efficiency = eta_hydro_out)

network.add("Bus",
            "Bel hydro bus",
            carrier = "hydro")
# Connect the store to the bus
network.add("Store",
            "Bel PHS",
            bus = "Bel hydro bus",
            #e_nom_extendable = True,
            e_nom = cap_hydro['Bel']*9.33,
            e_cyclic = True,
            capital_cost = capital_cost_hydro)

# Add the link water pumping, which transport energy from electricity to hydro
# with 87 % efficiency (cost assumed to be included in hydro as I couldn't find any cost of conversion)
network.add("Link",
            "Bel water pumping",
            bus0 = "Bel electricity bus",
            bus1 = "Bel hydro bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['Bel'],
            efficiency = eta_hydro_in)

# Add link converting energy from the water into electricity
network.add("Link",
            "Bel water to electricity",
            bus0 = "Bel hydro bus",
            bus1 = "Bel electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['Bel'],
            efficiency = eta_hydro_out)

network.add("Bus",
            "Nor hydro bus",
            carrier = "hydro")
# Connect the store to the bus
network.add("Store",
            "Nor PHS",
            bus = "Nor hydro bus",
            #e_nom_extendable = True,
            e_nom = cap_hydro['Nor']*9.33,
            e_cyclic = True,
            capital_cost = capital_cost_hydro)

# Add the link water pumping, which transport energy from electricity to hydro
# with 87 % efficiency (cost assumed to be included in hydro as I couldn't find any cost of conversion)
network.add("Link",
            "Nor water pumping",
            bus0 = "Nor electricity bus",
            bus1 = "Nor hydro bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['Nor'],
            efficiency = eta_hydro_in)

# Add link converting energy from the water into electricity
network.add("Link",
            "Nor water to electricity",
            bus0 = "Nor hydro bus",
            bus1 = "Nor electricity bus",
            #p_nom_extendable = True,
            p_nom = cap_hydro['Nor'],
            efficiency = eta_hydro_out)

# Add battery storage
capital_cost_bat = annuity(n_bat,dr)*c0_bat*(1+FOM_bat)
network.madd("Bus",
            nodes_names+" battery bus",
            carrier = "battery")

# Connect store to the bus
network.madd("Store",
            nodes_names+" battery storage",
            bus = nodes_names+" battery bus",
            e_nom_extendable = True,
            e_cyclic = True,
            standing_loss = SL_bat,
            capital_cost = capital_cost_bat)
# Add inverter/charger to charge the batteries
capital_cost_bat_inv = (annuity(n_bat_inv,dr)*c0_bat_inv*(1+FOM_bat_inv))/2
network.madd("Link",
            nodes_names+" charger",
            bus0 = nodes_names+" electricity bus",
            bus1 = nodes_names+" battery bus",
            p_nom_extendable = True,
            efficiency = eta_bat_in,
            capital_cost = capital_cost_bat_inv)

# Add inverter to convert battery power to electricity
network.madd("Link",
            nodes_names+" inverter",
            bus0 = nodes_names+" battery bus",
            bus1 = nodes_names+" electricity bus",
            p_nom_extendable = True,
            efficiency = eta_bat_out,
            capital_cost = capital_cost_bat_inv)

# %% Heat

# Gas boilers
capital_cost_GB = (annuity(n_GB,dr)*c0_GB*(1+FOM_GB))
marginal_cost_GB = c_gas/eta_GB
network.madd("Generator",
             nodes_names+" GB",
             bus=nodes_names+" heat bus",
             p_nom_extendable=True,
             carrier="gas",
             capital_cost=capital_cost_GB,
             marginal_cost = marginal_cost_GB)

# Heat pumps
capital_cost_HP = annuity(n_HP,dr)*c0_HP*(1+FOM_HP)
network.madd("Link",
             nodes_names+" HP",
             bus0 = nodes_names+" electricity bus",
             bus1 = nodes_names+" heat bus",
             p_nom_extendable = True,
             efficiency = eta_HP,
             capital_cost = capital_cost_HP)
# %% Solving the problem using Gurobi

network.lopf(network.snapshots, 
             pyomo=False,
             solver_name='gurobi')

# %% Plots
# Pie charts
UK_pie_labels = ['Onshore wind',
              'Solar',
              # 'OCGT',
              'CHP',
              'Nuclear']
UK_sizes = [network.generators_t.p['UK onwind'].sum(),
            network.generators_t.p['UK solar'].sum(),
            # network.generators_t.p['UK OCGT'].sum(),
            network.generators_t.p['UK CHP'].sum(),
            network.generators_t.p['UK nuc'].sum()]
UK_colors = ['blue','orange','red','green']

Fra_pie_labels = ['Onshore wind',
              'Solar',
              # 'OCGT',
              'CHP',
              'Nuclear']
Fra_sizes = [network.generators_t.p['Fra onwind'].sum(),
            network.generators_t.p['Fra solar'].sum(),
            # network.generators_t.p['Fra OCGT'].sum(),
            network.generators_t.p['Fra CHP'].sum(),
            network.generators_t.p['Fra nuc'].sum()]
Fra_colors = ['blue','orange','red','green']

ROI_pie_labels = ['Onshore wind',
              # 'OCGT',
              'CHP']
ROI_sizes = [network.generators_t.p['ROI onwind'].sum(),
            # network.generators_t.p['ROI OCGT'].sum(),
            network.generators_t.p['ROI CHP'].sum()]
ROI_colors = ['blue','red']

Net_pie_labels = ['Onshore wind',
              'Solar',
              # 'OCGT',
              'CHP',
              'Nuclear']
Net_sizes = [network.generators_t.p['Net onwind'].sum(),
            network.generators_t.p['Net solar'].sum(),
            # network.generators_t.p['Net OCGT'].sum(),
            network.generators_t.p['Net CHP'].sum(),
            network.generators_t.p['Net nuc'].sum()]
Net_colors = ['blue','orange','red','green']

Bel_pie_labels = ['Onshore wind',
               'Solar',
              # 'OCGT',
              'CHP',
              'Nuclear']
Bel_sizes = [network.generators_t.p['Bel onwind'].sum(),
            network.generators_t.p['Bel solar'].sum(),
            # network.generators_t.p['Bel OCGT'].sum(),
            network.generators_t.p['Bel CHP'].sum(),
            network.generators_t.p['Bel nuc'].sum()]
Bel_colors = ['blue','orange','red','green']

Nor_pie_labels = ['Onshore wind',
              'Hydro']
Nor_sizes = [network.generators_t.p['Nor onwind'].sum(),
            network.generators_t.p['Nor hydropower'].sum()]
Nor_colors = ['blue','cyan']

Den_pie_labels = ['Onshore wind',
              'Solar',
              # 'OCGT',
              'CHP']
Den_sizes = [network.generators_t.p['Den onwind'].sum(),
            network.generators_t.p['Den solar'].sum(),
            # network.generators_t.p['Den OCGT'].sum(),
            network.generators_t.p['Den CHP'].sum()]
Den_colors = ['blue','orange','brown','red']

fig1, RES1 = plt.subplots(4,2)
RES1[0,0].pie(UK_sizes,
              colors=UK_colors,
              labels=UK_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[0,1].pie(Fra_sizes,
              colors=Fra_colors,
              labels=Fra_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,0].pie(ROI_sizes,
              colors=ROI_colors,
              labels=ROI_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,1].pie(Net_sizes,
              colors=Net_colors,
              labels=Net_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[2,0].pie(Bel_sizes,
              colors=Bel_colors,
              labels=Bel_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[2,1].pie(Nor_sizes,
              colors=Nor_colors,
              labels=Nor_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[3,0].pie(Den_sizes,
              colors=Den_colors,
              labels=Den_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,1].axis('equal')
RES1[0,0].set_title('United Kingdom', y=0.9)
RES1[0,1].set_title('France', y=0.9)
RES1[1,0].set_title('Ireland', y=0.9)
RES1[1,1].set_title('Netherlands', y=0.9)
RES1[2,0].set_title('Belgium',y=0.9)
RES1[2,1].set_title('Norway',y=0.9)
RES1[3,0].set_title('Denmark',y=0.9)


n = 2  #Week
s = 168*(n-2)
f = 168*n
con = 1

fig5, RES5 = plt.subplots(2,4)
RES5[0,0].plot(network.loads_t.p['UK load'][s:f]/con, color='black', label='Demand')
RES5[0,0].plot(network.generators_t.p['UK onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,0].plot(network.generators_t.p['UK solar'][s:f]/con, color='orange', label='Solar')
# RES5[0,0].plot(network.generators_t.p['UK OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[0,0].plot(network.generators_t.p['UK CHP'][s:f]/con, color='red', label='CHP')
RES5[0,0].plot(network.generators_t.p['UK nuc'][s:f]/con, color='green', label='Nuclear')


RES5[0,1].plot(network.loads_t.p['Fra load'][s:f]/con, color='black', label='Demand')
RES5[0,1].plot(network.generators_t.p['Fra onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,1].plot(network.generators_t.p['Fra solar'][s:f]/con, color='orange', label='Solar')
# RES5[0,1].plot(network.generators_t.p['Fra OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[0,1].plot(network.generators_t.p['Fra CHP'][s:f]/con, color='red', label='CHP')
RES5[0,1].plot(network.generators_t.p['Fra nuc'][s:f]/con, color='green', label='Nuclear')

RES5[1,0].plot(network.loads_t.p['ROI load'][s:f]/con, color='black', label='Demand')
RES5[1,0].plot(network.generators_t.p['ROI onwind'][s:f]/con, color='blue', label='Onshore wind')
# RES5[1,0].plot(network.generators_t.p['ROI OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[1,0].plot(network.generators_t.p['ROI CHP'][s:f]/con, color='red', label='CHP')

RES5[1,1].plot(network.loads_t.p['Net load'][s:f]/con, color='black', label='Demand')
RES5[1,1].plot(network.generators_t.p['Net onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[1,1].plot(network.generators_t.p['Net solar'][s:f]/con, color='orange', label='Solar')
# RES5[1,1].plot(network.generators_t.p['Net OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[1,1].plot(network.generators_t.p['Net CHP'][s:f]/con, color='red', label='CHP')
RES5[1,1].plot(network.generators_t.p['Net nuc'][s:f]/con, color='green', label='Nuclear')

RES5[1,2].plot(network.loads_t.p['Bel load'][s:f]/con, color='black', label='Demand')
RES5[1,2].plot(network.generators_t.p['Bel onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[1,2].plot(network.generators_t.p['Bel solar'][s:f]/con, color='orange', label='Solar')
# RES5[1,2].plot(network.generators_t.p['Bel OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[1,2].plot(network.generators_t.p['Bel CHP'][s:f]/con, color='red', label='CHP')
RES5[1,2].plot(network.generators_t.p['Bel nuc'][s:f]/con, color='green', label='Nuclear')

RES5[0,2].plot(network.loads_t.p['Nor load'][s:f]/con, color='black', label='Demand')
RES5[0,2].plot(network.generators_t.p['Nor onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,2].plot(network.generators_t.p['Nor hydropower'][s:f]/con, color='cyan', label='Hydropower')


RES5[0,3].plot(network.loads_t.p['Den load'][s:f]/con, color='black', label='Demand')
RES5[0,3].plot(network.generators_t.p['Den onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,3].plot(network.generators_t.p['Den solar'][s:f]/con, color='orange', label='Solar')
# RES5[0,3].plot(network.generators_t.p['Den OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[0,3].plot(network.generators_t.p['Den CHP'][s:f]/con, color='red', label='CHP')

RES5[0,0].set_title('United Kingdom')
RES5[0,1].set_title('France')
RES5[1,0].set_title('Ireland')
RES5[1,1].set_title('Netherlands')
RES5[1,2].set_title('Belgium')
RES5[0,2].set_title('Norway')
RES5[0,3].set_title('Denmark')
fig5.autofmt_xdate()
fig5.set_figwidth(20)
fig5.set_figheight(10)

fig5, RES5 = plt.subplots(2,4)
RES5[0,0].plot(network.loads_t.p['UK heat load'][s:f]/con, color='black', label='Demand')
RES5[0,0].plot(network.generators_t.p['UK GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[0,0].plot(network.links_t.p1['UK HP'][s:f]/con*(-1), color='blue', label='Heat pump')



RES5[0,1].plot(network.loads_t.p['Fra heat load'][s:f]/con, color='black', label='Demand')
RES5[0,1].plot(network.generators_t.p['Fra GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[0,1].plot(network.links_t.p1['Fra HP'][s:f]/con*(-1), color='blue', label='Heat pump')


RES5[1,0].plot(network.loads_t.p['ROI heat load'][s:f]/con, color='black', label='Demand')
RES5[1,0].plot(network.generators_t.p['ROI GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[1,0].plot(network.links_t.p1['ROI HP'][s:f]/con*(-1), color='blue', label='Heat pump')


RES5[1,1].plot(network.loads_t.p['Net heat load'][s:f]/con, color='black', label='Demand')
RES5[1,1].plot(network.generators_t.p['Net GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[1,1].plot(network.links_t.p1['Net HP'][s:f]/con*(-1), color='blue', label='Heat pump')

RES5[1,2].plot(network.loads_t.p['Bel heat load'][s:f]/con, color='black', label='Demand')
RES5[1,2].plot(network.generators_t.p['Bel GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[1,2].plot(network.links_t.p1['Bel HP'][s:f]/con*(-1), color='blue', label='Heat pump')


RES5[0,2].plot(network.loads_t.p['Nor heat load'][s:f]/con, color='black', label='Demand')
RES5[0,2].plot(network.generators_t.p['Nor GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[0,2].plot(network.links_t.p1['Nor HP'][s:f]/con*(-1), color='blue', label='Heat pump')


RES5[0,3].plot(network.loads_t.p['Den heat load'][s:f]/con, color='black', label='Demand')
RES5[0,3].plot(network.generators_t.p['Den GB'][s:f]/con, color='Brown', label='Gas boiler')
RES5[0,3].plot(network.links_t.p1['Den HP'][s:f]/con*(-1), color='blue', label='Heat pump')


RES5[0,0].set_title('United Kingdom')
RES5[0,1].set_title('France')
RES5[1,0].set_title('Ireland')
RES5[1,1].set_title('Netherlands')
RES5[1,2].set_title('Belgium')
RES5[0,2].set_title('Norway')
RES5[0,3].set_title('Denmark')
fig5.autofmt_xdate()
fig5.set_figwidth(20)
fig5.set_figheight(10)


UK_pie_labels = ['Heat pump',
              'Gas boiler']
UK_sizes = [network.generators_t.p['UK GB'].sum(),
            network.links_t.p1['UK HP'].sum()*(-1)]
UK_colors = ['brown','blue']

Fra_pie_labels = ['Heat pump',
              'Gas boiler']
Fra_sizes = [network.generators_t.p['Fra GB'].sum(),
            network.links_t.p1['Fra HP'].sum()*(-1)]
Fra_colors = ['brown','blue']

ROI_pie_labels = ['Heat pump',
              'Gas boiler']
ROI_sizes = [network.generators_t.p['ROI GB'].sum(),
            network.links_t.p1['ROI HP'].sum()*(-1)]
ROI_colors =['brown','blue']
Net_pie_labels = ['Heat pump',
              'Gas boiler']
Net_sizes = [network.generators_t.p['Net GB'].sum(),
            network.links_t.p1['Net HP'].sum()*(-1)]
Net_colors = ['brown','blue']

Bel_pie_labels = ['Heat pump',
              'Gas boiler']
Bel_sizes = [network.generators_t.p['Bel GB'].sum(),
            network.links_t.p1['Bel HP'].sum()*(-1)]
Bel_colors = ['brown','blue']

Nor_pie_labels = ['Heat pump',
              'Gas boiler']
Nor_sizes = [network.generators_t.p['Nor GB'].sum(),
            network.links_t.p1['Nor HP'].sum()*(-1)]
Nor_colors = ['brown','blue']

Den_pie_labels = ['Heat pump',
              'Gas boiler']
Den_sizes = [network.generators_t.p['Den GB'].sum(),
            network.links_t.p1['Den HP'].sum()*(-1)]
Den_colors = ['brown','blue']

fig6, RES1 = plt.subplots(3,3)
RES1[0,0].pie(UK_sizes,
              colors=UK_colors,
              labels=UK_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[0,1].pie(Fra_sizes,
              colors=Fra_colors,
              labels=Fra_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[0,2].pie(ROI_sizes,
              colors=ROI_colors,
              labels=ROI_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,0].pie(Net_sizes,
              colors=Net_colors,
              labels=Net_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,1].pie(Bel_sizes,
              colors=Bel_colors,
              labels=Bel_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,2].pie(Nor_sizes,
              colors=Nor_colors,
              labels=Nor_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[2,0].pie(Den_sizes,
              colors=Den_colors,
              labels=Den_pie_labels,
              wedgeprops = {'linewidth':0})
RES1[1,1].axis('equal')
RES1[0,0].set_title('United Kingdom', y=1)
RES1[0,1].set_title('France', y=1)
RES1[0,2].set_title('Ireland', y=1)
RES1[1,0].set_title('Netherlands', y=1)
RES1[1,1].set_title('Belgium',y=1)
RES1[1,2].set_title('Norway',y=1)
RES1[2,0].set_title('Denmark',y=1)
fig6.set_figwidth(10)
fig6.set_figheight(10)

# %% Mega plot
fig5, RES5 = plt.subplots(2,4)
RES5[0,0].plot(network.loads_t.p['UK load'][s:f]/con, color='black', label='Demand')
RES5[0,0].plot(network.generators_t.p['UK onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,0].plot(network.generators_t.p['UK solar'][s:f]/con, color='orange', label='Solar')
# RES5[0,0].plot(network.generators_t.p['UK OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[0,0].plot(network.generators_t.p['UK CHP'][s:f]/con, color='red', label='CHP')
RES5[0,0].plot(network.generators_t.p['UK nuc'][s:f]/con, color='green', label='Nuclear')


RES5[0,1].plot(network.loads_t.p['Fra load'][s:f]/con, color='black', label='Demand')
RES5[0,1].plot(network.generators_t.p['Fra onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,1].plot(network.generators_t.p['Fra solar'][s:f]/con, color='orange', label='Solar')
# RES5[0,1].plot(network.generators_t.p['Fra OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[0,1].plot(network.generators_t.p['Fra CHP'][s:f]/con, color='red', label='CHP')
RES5[0,1].plot(network.generators_t.p['Fra nuc'][s:f]/con, color='green', label='Nuclear')

RES5[1,0].plot(network.loads_t.p['ROI load'][s:f]/con, color='black', label='Demand')
RES5[1,0].plot(network.generators_t.p['ROI onwind'][s:f]/con, color='blue', label='Onshore wind')
# RES5[1,0].plot(network.generators_t.p['ROI OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[1,0].plot(network.generators_t.p['ROI CHP'][s:f]/con, color='red', label='CHP')

RES5[1,1].plot(network.loads_t.p['Net load'][s:f]/con, color='black', label='Demand')
RES5[1,1].plot(network.generators_t.p['Net onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[1,1].plot(network.generators_t.p['Net solar'][s:f]/con, color='orange', label='Solar')
# RES5[1,1].plot(network.generators_t.p['Net OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[1,1].plot(network.generators_t.p['Net CHP'][s:f]/con, color='red', label='CHP')
RES5[1,1].plot(network.generators_t.p['Net nuc'][s:f]/con, color='green', label='Nuclear')

RES5[1,2].plot(network.loads_t.p['Bel load'][s:f]/con, color='black', label='Demand')
RES5[1,2].plot(network.generators_t.p['Bel onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[1,2].plot(network.generators_t.p['Bel solar'][s:f]/con, color='orange', label='Solar')
# RES5[1,2].plot(network.generators_t.p['Bel OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[1,2].plot(network.generators_t.p['Bel CHP'][s:f]/con, color='red', label='CHP')
RES5[1,2].plot(network.generators_t.p['Bel nuc'][s:f]/con, color='green', label='Nuclear')

RES5[0,2].plot(network.loads_t.p['Nor load'][s:f]/con, color='black', label='Demand')
RES5[0,2].plot(network.generators_t.p['Nor onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,2].plot(network.generators_t.p['Nor hydropower'][s:f]/con, color='cyan', label='Hydropower')


RES5[0,3].plot(network.loads_t.p['Den load'][s:f]/con, color='black', label='Demand')
RES5[0,3].plot(network.generators_t.p['Den onwind'][s:f]/con, color='blue', label='Onshore wind')
RES5[0,3].plot(network.generators_t.p['Den solar'][s:f]/con, color='orange', label='Solar')
# RES5[0,3].plot(network.generators_t.p['Den OCGT'][s:f]/con, color='brown', label='OCGT')
RES5[0,3].plot(network.generators_t.p['Den CHP'][s:f]/con, color='red', label='CHP')

RES5[0,0].set_title('United Kingdom')
RES5[0,1].set_title('France')
RES5[1,0].set_title('Ireland')
RES5[1,1].set_title('Netherlands')
RES5[1,2].set_title('Belgium')
RES5[0,2].set_title('Norway')
RES5[0,3].set_title('Denmark')
fig5.autofmt_xdate()
fig5.set_figwidth(20)
fig5.set_figheight(10)

# %% Ultra mega plot
UK_pie_labels = ['Onshore wind',
              'Solar',
              'CHP',
              # 'Nuclear',
              'PHS',
              # 'Battery storage'
              ]
UK_sizes = [network.generators_t.p['UK onwind'].sum(),
            network.generators_t.p['UK solar'].sum(),
            # network.generators_t.p['UK OCGT'].sum(),
            network.generators_t.p['UK CHP'].sum(),
            # network.generators_t.p['UK nuc'].sum(),
            network.links_t.p1['UK water to electricity'].sum()*(-1),
            # network.links_t.p1['UK inverter'].sum()*(-1)
            ]


UK_colors = ['blue','orange','red','cyan']

Fra_pie_labels = ['Onshore wind',
               'Solar',
              'CHP',
              # 'Nuclear',
              'PHS',
              # 'Battery storage'
              ]
Fra_sizes = [network.generators_t.p['Fra onwind'].sum(),
            network.generators_t.p['Fra solar'].sum(),
            # network.generators_t.p['Fra OCGT'].sum(),
            network.generators_t.p['Fra CHP'].sum(),
            # network.generators_t.p['Fra nuc'].sum(),
            network.links_t.p1['Fra water to electricity'].sum()*(-1),
            # network.links_t.p1['Fra inverter'].sum()*(-1)
            ]
Fra_colors = ['blue','orange','red','cyan']

ROI_pie_labels = ['Onshore wind',
              # 'OCGT',
              'CHP',
              'PHS',
              # 'Battery storage'
              ]
ROI_sizes = [network.generators_t.p['ROI onwind'].sum(),
            # network.generators_t.p['ROI OCGT'].sum(),
            network.generators_t.p['ROI CHP'].sum(),
            network.links_t.p1['ROI water to electricity'].sum()*(-1),
            # network.links_t.p1['ROI inverter'].sum()*(-1)
            ]
ROI_colors = ['blue','red','cyan']

Net_pie_labels = [
    # 'Onshore wind',
              # 'Solar',
              # 'OCGT',
              'CHP',
              # 'Nuclear',
              # 'Battery storage'
              ]
Net_sizes = [
    # network.generators_t.p['Net onwind'].sum(),
            # network.generators_t.p['Net solar'].sum(),
            # network.generators_t.p['Net OCGT'].sum(),
            network.generators_t.p['Net CHP'].sum(),
            # network.generators_t.p['Net nuc'].sum(),
            # network.links_t.p1['Net inverter'].sum()*(-1)
            ]
Net_colors = ['red']

Bel_pie_labels = [
    # 'Onshore wind',
               'Solar',
              'CHP',
              # 'Nuclear',
              'PHS',
              # 'Battery storage'
              ]
Bel_sizes = [
    # network.generators_t.p['Bel onwind'].sum(),
            network.generators_t.p['Bel solar'].sum(),
            # network.generators_t.p['Bel OCGT'].sum(),
            network.generators_t.p['Bel CHP'].sum(),
            # network.generators_t.p['Bel nuc'].sum(),
            network.links_t.p1['Bel water to electricity'].sum()*(-1),
            # network.links_t.p1['Bel inverter'].sum()*(-1)
            ]
Bel_colors = ['orange','red','cyan']

Nor_pie_labels = [
    'Onshore wind',
              # 'Hydro',
              'PHS',
               'Battery storage'
              ]
Nor_sizes = [
    network.generators_t.p['Nor onwind'].sum(),
            # network.generators_t.p['Nor hydropower'].sum(),
            network.links_t.p1['Nor water to electricity'].sum()*(-1),
            network.links_t.p1['Nor inverter'].sum()*(-1)
            ]
Nor_colors = ['blue','cyan','grey']

Den_pie_labels = ['Onshore wind',
              'Solar',
              # 'OCGT',
              'CHP',
              # 'Battery storage'
              ]
Den_sizes = [network.generators_t.p['Den onwind'].sum(),
            network.generators_t.p['Den solar'].sum(),
            # network.generators_t.p['Den OCGT'].sum(),
            network.generators_t.p['Den CHP'].sum(),
            # network.links_t.p1['Fra water to electricity'].sum()*(-1),
            # network.links_t.p1['Den inverter'].sum()*(-1)
            ]
Den_colors = ['blue','orange','red']
fig1, RES1 = plt.subplots(2,4,figsize=(12,4))
RES1[0,0].pie(UK_sizes,
              colors=UK_colors,
              labels=UK_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[0,1].pie(Fra_sizes,
              colors=Fra_colors,
              labels=Fra_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[0,2].pie(ROI_sizes,
              colors=ROI_colors,
              labels=ROI_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[0,3].pie(Net_sizes,
              colors=Net_colors,
              labels=Net_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[1,0].pie(Bel_sizes,
              colors=Bel_colors,
              labels=Bel_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[1,1].pie(Nor_sizes,
              colors=Nor_colors,
              labels=Nor_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[1,2].pie(Den_sizes,
              colors=Den_colors,
              labels=Den_pie_labels,
              wedgeprops = {'linewidth':0},autopct='%1.1f%%')
RES1[1,1].axis('equal')
RES1[0,0].set_title('United Kingdom', y=1)
RES1[0,1].set_title('France', y=1)
RES1[0,2].set_title('Ireland', y=1)
RES1[0,3].set_title('Netherlands', y=1)
RES1[1,0].set_title('Belgium',y=1)
RES1[1,1].set_title('Norway',y=1)
RES1[1,2].set_title('Denmark',y=1)
RES1[1,3].axis('off')

# %% Prints
# OCGT_gen = network.generators_t.p[CHP_names+' OCGT'].sum().sum()
# OCGT_co2 = (OCGT_gen*0.19)/eta_OCGT
CHP_gen = network.generators_t.p[CHP_names+' CHP'].sum().sum()
CHP_co2 = (CHP_gen*0.19)/eta_CHP
GB_gen =  network.generators_t.p[nodes_names+' GB'].sum().sum()
GB_co2 = (GB_gen*0.19)/eta_GB

CO2_tot=CHP_co2+GB_co2

## System 3 (DK-1 and DK-2)

# Print total cost
print("\nThe total CO2 emission is:\n",CO2_tot," [tonne]")
print("\nTotal cost:\n",network.objective/network.loads_t.p.sum().sum(),
      " [€/MWh]")
print("\nHeat and electricity prices:\n","Electricity:",
      network.objective/network.loads_t.p[nodes_names+" load"].sum().sum(),
      "\n Heat:",network.objective/network.loads_t.p[nodes_names+" heat load"].sum().sum())
print("\nCost in every country:\n",network.objective/network.loads_t.p.sum(),
      "\n[€/MWh]")


# Print optimal capacity for every generator
print("\nOptimal capacity for every generator:\n",
      network.generators.p_nom_opt,"\n[MW]")

# Print optimal capacity for link
print("\nOptimal capacity for the links:\n",
      network.links.p_nom_opt,"\n[MW]")




"""# Winter plot
fig1, RES1 = plt.subplots()
RES1.plot(network.loads_t.p['load'][0:168], color='black', label='Demand')
RES1.plot(network.generators_t.p['onwind'][0:168], color='blue', label='Onshore wind')
# RES1.plot(network.generators_t.p['offwind'][0:168], color='cyan', label='Offshore wind')
RES1.plot(network.generators_t.p['solar'][0:168], color='orange', label='Solar')
RES1.plot(network.generators_t.p['CHP'][0:168], color='red', label='CHP')
RES1.plot(network.generators_t.p['OCGT'][0:168], color='brown', label='Gas (OCGT)')
RES1.plot(network.generators_t.p['nuc'][0:168], color='green', label='Nuclear')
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
RES2.plot(network.generators_t.p['OCGT'][4345:4513], color='brown', label='Gas (OCGT)')
RES2.plot(network.generators_t.p['nuc'][4345:4513], color='green', label='Nuclear')
RES2.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
fig2.autofmt_xdate()
RES2.set_title('Dispatch time series for the first week of July, 2019')
RES2.set_xlabel('Date')
RES2.set_ylabel('Demand and generation [MW]')

# Pie chart
labels = ['Onshore wind',
          'Solar',
          'CHP',
          'Gas (OCGT)',
          'PHS']
sizes = [network.generators_t.p['onwind'].sum(),
         network.generators_t.p['solar'].sum(),
         network.generators_t.p['CHP'].sum(),
         network.generators_t.p['OCGT'].sum(),
         network.links_t.p1['water to electricity'].sum()*(-1)]
colors = ['blue','orange','red','brown']
fig3, RES3 = plt.subplots()
RES3.pie(sizes, 
        colors=colors, 
        labels=labels, 
        wedgeprops={'linewidth':0},autopct='%1.1f%%')
RES3.axis('equal')
RES3.set_title('Electricity mix', y=1.07)

# Plotting for the entire year to see when the storage technologies becomes relevant
fig4, RES4 = plt.subplots()
#RES4.plot(network.links_t.p1['water to electricity']['2019-04-18':'2019-04-23']*(-1),label = 'Discharge')
RES4.plot(network.links_t.p1['inverter']['2019-04-18':'2019-04-23']*(-1),label = 'Charge')
fig4.autofmt_xdate()
RES4.set_title('Dispatch time series for storage technologies througout 2019')
RES4.set_xlabel('Date')
RES4.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
RES4.set_ylabel('Generation [MW]')

fig4, RES4 = plt.subplots()
#RES4.plot(network.links_t.p1['water to electricity']*(-1),label = 'PHS')
RES4.plot(network.links_t.p1['inverter']*(-1),label = 'Battery')
fig4.autofmt_xdate()
RES4.legend(fancybox=True, shadow=True, loc='best',prop={'size': 7})
RES4.set_title('Dispatch time series for storage technologies througout 2019')
RES4.set_xlabel('Date')
RES4.set_ylabel('Generation [MW]')

# Duration curves
Dur_onwind = network.generators_t.p['onwind']/network.generators.p_nom_opt['onwind']
# Dur_offwind = network.generators_t.p['offwind']/network.generators.p_nom_opt['offwind']
Dur_solar = network.generators_t.p['solar']/network.generators.p_nom_opt['solar']
Dur_CHP = network.generators_t.p['CHP']/network.generators.p_nom_opt['CHP']
Dur_OCGT = network.generators_t.p['OCGT']/network.generators.p_nom_opt['OCGT']
Dur_nuc = network.generators_t.p['nuc']/network.generators.p_nom_opt['nuc']

Dur_onwind = Dur_onwind.sort_values(ascending=False).reset_index(drop=True)
# Dur_offwind = Dur_offwind.sort_values(ascending=False).reset_index(drop=True)
Dur_solar = Dur_solar.sort_values(ascending=False).reset_index(drop=True)
Dur_CHP = Dur_CHP.sort_values(ascending=False).reset_index(drop=True)
Dur_OCGT = Dur_OCGT.sort_values(ascending=False).reset_index(drop=True)
Dur_nuc = Dur_nuc.sort_values(ascending=False).reset_index(drop=True)

Dur_onwind = network.generators_t.p['onwind']
Dur_offwind = network.generators_t.p['offwind']
Dur_solar = network.generators_t.p['solar']
Dur_CHP = network.generators_t.p['CHP']
Dur_OCGT = network.generators_t.p['OCGT']
Dur_nuc = network.generators_t.p['nuc']

Dur_onwind = Dur_onwind.sort_values(ascending=False).reset_index(drop=True)
Dur_offwind = Dur_offwind.sort_values(ascending=False).reset_index(drop=True)
Dur_solar = Dur_solar.sort_values(ascending=False).reset_index(drop=True)
Dur_CHP = Dur_CHP.sort_values(ascending=False).reset_index(drop=True)
Dur_OCGT = Dur_OCGT.sort_values(ascending=False).reset_index(drop=True)
Dur_nuc = Dur_nuc.sort_values(ascending=False).reset_index(drop=True


fig5, RES5 = plt.subplots()
RES5.plot(Dur_onwind, color = 'blue',label = 'Onshore wind')
# RES5.plot(Dur_offwind, color='cyan', label='Offshore wind')
RES5.plot(Dur_solar, color='orange', label='Solar')
RES5.plot(Dur_CHP, color='red', label='CHP')
RES5.plot(Dur_OCGT, color='brown', label='Gas (OCGT)')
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
      network.links.p_nom_opt,"\n[MW]")"""