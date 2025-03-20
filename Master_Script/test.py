import numpy as np
import pandas as pd
import random
import config
import math
from model import HecRas
import os
import win32com.client
import rasfileparser
from model import HecRas
import h5py
import geopandas as gpd
import shapely
import rasterio as rio


def optimize_nelder_mead(initial_simplex=None):
    if config.cal_EG_slope is True:
        initial_values = [config.upstream_friction_slope, config.downstream_friction_slope]
    elif config.cal_indirect is True:
        initial_values = config.Man_n_vals
        initial_values.append(config.Q_params_vals[0])
    elif config.independent_structures is True:
        initial_values = []
        [initial_values.append(n) for n in config.Man_n_vals]
        initial_values.append(config.Man_n_vals[0])
        print(config.Man_n_vals)
        # initial_values = config.Man_n_vals
        # initial_values.append(config.Man_n_vals[0])

    else:
        initial_values = config.Man_n_vals

    x0 = np.array(initial_values)
    bounds = config.bounds
    # bounds = np.array(config.bounds)
    # bounds = scipy.optimize.Bounds(config.bounds)

    print(x0)
    print('')


list = [7, 1, 5, 6, 10]
for x in range(len(list)):
    optimize_nelder_mead()





# hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
#                   config.plan_filename, config.lchdf_filename)
# hecmodel.change_friction_slopes(ds_norm=0.0015)

# path = r'S:\Water_Management\Site Models\43B 05990 Mill Cr nr Emigrant\HECRAS\Output\channel_output\batch\model_iterations.csv'
#
# it_df = pd.read_csv(path)
# print(it_df)
# ref_df = pd.DataFrame(columns=it_df.columns)
# tail = it_df.iloc[-1:]
# # tail = it_df.tail[1]
# print(tail)
# ref_df = pd.concat([ref_df, tail], ignore_index=True)
# print(ref_df)

# fa_gdf = gpd.read_file(config.grid_filename)
# print(fa_gdf.columns.to_list())

# # Get cell index of grid
# fa_gdf = gpd.read_file(config.grid_filename)
# # get projection info of cell grid
# crs = fa_gdf.crs
#
# in_df = pd.read_csv(config.WSP_filename)
# pts_array = gpd.points_from_xy(in_df['Easting'], in_df['Northing'], crs=crs)
# pts_gdf = gpd.GeoDataFrame(in_df, geometry=pts_array, crs=crs)
# overlay = fa_gdf.overlay(pts_gdf, how='intersection', keep_geom_type=False)
#
# in_df['Cell_Index'] = overlay['Cell Index']
# in_df = in_df.drop(columns='geometry')
# in_df.to_csv(config.WSP_filename, index=False)
# print("Cell Index Updated")
# q_val = 5.68392
# Obs_df = pd.read_csv(config.WSP_filename)
#     # read channel centerline for referencing water surface profiles (display only)
# cntrln_df = gpd.read_file(config.Cntrln_filename)
# # Remove points outside the model grid
# Obs_df = Obs_df[Obs_df['Cell_Index'] != 0.0].reset_index()
# hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
#                   config.plan_filename)
# phdf = hecmodel.load_current_plan_results(config.phdf_filename)
#         # get last time step of simulation
# ras_wse = phdf[-1]
# # get water surface elevation data at reference points for model run
# ras_wse_pnt = float(ras_wse[Obs_df['Cell_Index'].astype(int)])  # list?
# print(Obs_df['Cell_Index'])
# print(f"WSE: {ras_wse_pnt}")
# print(type(config.gauge_el_NAVD88m))
# # archives wse profiles for each model run with additional cell information
# # if it doesn't exist, initialize it by creating the 1st entry
# if not config.rating_curve_filename.is_file():
#     rc_df = pd.DataFrame(columns=['Elev_orif', 'WSE(m)', 'stage(m)', 'Q(m^3/s)', 'stage(ft)', 'Q(cfs)'])
#     new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': ras_wse_pnt,
#                'stage(m)': (ras_wse_pnt - config.gauge_el_NAVD88m), 'Q(m^3/s)': q_val,
#                'stage(ft)': round((ras_wse_pnt - config.gauge_el_NAVD88m) * 3.2808, 3),
#                'Q(cfs)': round(q_val * 35.31467, 1)}
#     rc_df.loc[len(rc_df)] = new_row
#     rc_df.to_csv(config.rating_curve_filename, index=False)
# else:
#     rc_df = pd.read_csv(config.rating_curve_filename)
#     new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': ras_wse_pnt,
#                'stage(m)': (ras_wse_pnt - config.gauge_el_NAVD88m), 'Q(m^3/s)': q_val,
#                'stage(ft)': round((ras_wse_pnt - config.gauge_el_NAVD88m) * 3.2808, 3),
#                'Q(cfs)': round(q_val * 35.31467, 1)}
#     rc_df.loc[len(rc_df)] = new_row
#     rc_df.to_csv(config.rating_curve_filename, index=False)

# fa_gdf = gpd.read_file(config.grid_filename)
# new_mann = [(b'NoData', 0.06, -9999.), (b'Field', 0.06, -9999.), (b'Riparian', 0.095, -9999.), (b'Channel', 0.04, -9999.)]
# new_mann = np.array(new_mann)
# print(new_mann.shape)
# print(new_mann)
#
# new_mann = np.hstack((new_mann))
# print(new_mann.shape)
# print(new_mann)

# with h5py.File(config.lchdf_filename, 'r') as lchf:
#     Man_tab = lchf["Variables"][:]  # "Classification Polygons/Attributes"
#     Nw_arr = np.array(Man_tab)
# print(Nw_arr)
# print(Nw_arr.shape)
#
# just_nval = np.array([n[1] for n in Nw_arr])
# just_nval[1] = 0.06
# just_nval[-1] = 0.045
# print(just_nval)
# print(just_nval.shape)
#
# with h5py.File(config.lchdf_filename, 'r+') as lchf:
#     Man_tab = lchf["Variables"]  # "Classification Polygons/Attributes"
#     Man_tab["ManningsN"] = just_nval
#
# with h5py.File(config.lchdf_filename, 'r') as lchf:
#     Man_tab = lchf["Variables"][:]  # "Classification Polygons/Attributes"
#     print(np.array(Man_tab))

# basin = gpd.read_file(r'C:\Users\CND367\Downloads\download (2)\layers\mussel_test.shp')
# prj = basin.crs
# print(prj)
#
# new_basin = basin.to_crs('epsg:5071')
# print(new_basin.crs)
# new_basin.to_file(r'C:\Users\CND367\Downloads\download (2)\layers\mussel_test.shp', driver='ESRI Shapefile')

# qlist_df = pd.read_csv(f'{config.input_directory}/Q_list.csv')
# q_list = qlist_df['Q(cfs)'].to_list()
# q_list = [round(q * 0.02832, 3) for q in q_list]
# stage_list = qlist_df['stage(ft)'].to_list()
#
# print(q_list)
# print(stage_list)




# # this outputs wse of all cells for last iteration

# hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
#                   config.plan_filename)
# result = hecmodel.load_current_plan_results(config.phdf_filename)
# result = result[-1]
# df = pd.DataFrame(result)
# df.to_csv(r"G:\WATER_MG\HEC-RAS\BozemanCr_41H08990\20_rc\df.csv")

# # define mannings values per region
# Man_n_params = ['UP_R_OVRB', 'UP_L_OVRB', 'DWN_R_OVRB', 'DWN_L_OVRB']
# Man_n_vals = [0.02, 0.03, 0.02, 0.03]
# Q_params = ['upstrmQ']
# Q_params_vals = [42.5]
# bounds = ((0.09, 0.3), (0.09, 0.3), (0.09, 0.3), (0.09, 0.3), (28.3, 85))
# i0_guess = ((0.09, 0.16), (0.09, 0.16), (0.09, 0.16), (0.09, 0.16), (42.0, 70.0))
# max_runs = 75
#
#
# i0_simp = np.array([[0.09, 0.09, 0.15, 0.15, 42.5],
#                     [0.09, 0.09, 0.15, 0.15, 70],
#                     [0.15, 0.15, 0.09, 0.09, 42.5],
#                     [0.15, 0.15, 0.09, 0.09, 70],
#                     [0.16, 0.16, 0.16, 0.16, 42.5],
#                     [0.09, 0.09, 0.09, 0.09, 70]])
#
# array_list = []
# temp_list = []
# for tup in range(0, len(i0_guess)):
#     lwr_nval = i0_guess[tup][0]
#     temp_list.append(lwr_nval)
# array_list.append(temp_list)
# temp_list = []
#
# if len(i0_guess) > 1:
#     for i in range(0, (len(i0_guess) - 1)):
#         for tup in range(0, len(i0_guess)):
#             nval = round(random.uniform(i0_guess[tup][0], i0_guess[tup][1]), 2)
#             temp_list.append(nval)
#         array_list.append(temp_list)
#         temp_list = []
#
# for tup in range(0, len(i0_guess)):
#     upr_nval = i0_guess[tup][1]
#     temp_list.append(upr_nval)
# array_list.append(temp_list)
#
#
# i0_simp = np.array(array_list)
# print(i0_simp)


# # Obs_df = pd.read_csv(config.WSP_filename)
# hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename, config.plan_filename)
# phdf = hecmodel.load_current_plan_results(config.phdf_filename)
# # get last time step of simulation
# ras_wse = phdf[-1]
# print(ras_wse)
# # get water surface elevation data at reference points for model run
# # ras_wse_pnts = ras_wse[Obs_df['Cell_Index'].astype(int).tolist()]
# # append to observation data frame
# # Obs_df['Modeled_WSE'] = ras_wse_pnts
#


# # read HDF5

# with h5py.File(config_indirect.phdf_filename, 'r') as rslt:
#     # for key in rslt.keys():
#     #     print(key)
#     #     print(type(rslt[key]))
#     print(rslt['Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series/Boundary Conditions/'].keys())

# 'Boundary Conditions/Upstream Inflow'
    # WSE = np.array(rslt["Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series/"
    #                     "2D Flow Areas/2D Flow Area/Water Surface"])

# 'Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series/Boundary Conditions/Upstream Inflow'
# q = 80.84
#
# with open(config_indirect.flow_filename, 'r', encoding='utf-8') as flow_plan:
#     lines = flow_plan.readlines()
#     entries = int(lines[5].split()[-1])
#     rows = int(math.ceil(entries / 10))
#     new_hydrogrh = []
#     increment = q / (entries - 1)
#
#     for v in range(0, entries):
#         if v == 0:
#             new_hydrogrh.append(0)
#         elif v == (entries - 2) or v == (entries - 1):
#             new_hydrogrh.append(q)
#         else:
#             val = round(v * increment, 3)
#             new_hydrogrh.append(val)
#     # print(new_hydrogrh)
#
#     hydrogrph_list = [[] for i in range(rows)]
#     list_num = 0
#     counter = 0
#     for v in new_hydrogrh:
#         if counter < 10:
#             hydrogrph_list[list_num].append(str(v))
#             counter += 1
#         else:
#             counter = 1
#             list_num += 1
#             hydrogrph_list[list_num].append(str(v))
#     # print(hydrogrph_list)
#
#     format_list = []
#     for lis in hydrogrph_list:
#         format_row_list = []
#         for string in lis:
#             leng = len(string)
#             for i in range(8 - leng):
#                 format_row_list.append(' ')
#             format_row_list.append(string)
#         format_list.append(''.join(format_row_list))
#     # print(format_list)
#
#     line_cntr = 0
#     for i in range(6, (6+rows)):
#         lines[i] = format_list[line_cntr]
#         lines[i] = lines[i] + '\n'
#         line_cntr += 1
#     # print(lines)
#
# with open(config_indirect.flow_filename, 'w', encoding='utf-8') as flow_plan:
#     flow_plan.writelines(lines)


# with h5py.File(config_indirect.phdf_filename, 'r') as phf:
#     sg_flw_tab = phf['Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series/'
#                      'Boundary Conditions/BCUpstream']
#     sg_flw_arr = np.array(sg_flw_tab)
#     print(sg_flw_arr)
# project = r'S:\Water_Management\Site Models\40G 10000 Sage Creek near Box Elder\HECRAS\RAS_files\SageCreek2.prj'
# ghdf_filename = r'S:\Water_Management\Site Models\40G 10000 Sage Creek near Box Elder\HECRAS\RAS_files\SageCreek2.g03.hdf'
# g_file = r'S:\Water_Management\Site Models\40G 10000 Sage Creek near Box Elder\HECRAS\RAS_files\SageCreek2.g03'
# chnl_n_val = 0.0457
# str_val = str(chnl_n_val).split('.')[1]
# print(str_val)
#
# with h5py.File(ghdf_filename, 'r') as rslt:
#     structure_n = rslt["Geometry/Structures/Mannings Data"]
#     print(np.result_type(structure_n))
#     structure_array = np.array(structure_n)
#     print(structure_array, '\n')
#     print(np.result_type(structure_array))
#
#
# with h5py.File(ghdf_filename, 'r+') as rslt:
#     structure_n = rslt["Geometry/Structures/Mannings Data"]
#     structure_array = np.array(structure_n)
#     structure_array[:, 1] = chnl_n_val
#     structure_n[...] = structure_array
#     print(structure_n[...], '\n')
#
#
# with h5py.File(ghdf_filename, 'r') as rslt:
#     structure_n = rslt["Geometry/Structures/Mannings Data"]
#     structure_array = np.array(structure_n)
#     print(structure_array)
#
#
# with open(g_file, 'r', encoding='utf-8') as geom_file:
#     lines = geom_file.readlines()
#
# str_val = str(chnl_n_val).split('.')[1]
# new_line = f'       0   .{str_val}\n'
# n_line_list = []
# for num, line in enumerate(lines, 0):
#     if 'Conn BR: BR Mann=' in line or 'Conn BR: XS Mann=' in line:
#         n_num = int(num + 1)
#         n_line_list.append(n_num)
# print(n_line_list)
# for i in n_line_list:
#     lines[i] = new_line
#
# with open(g_file, 'w', encoding='utf-8') as geom_file:
#     geom_file.writelines(lines)
# print("geom_file written")








#
# with h5py.File(config.phdf_filename, 'r') as rslt:
#     # WSE = np.array(rslt["Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series/"
#     #                     "2D Flow Areas/2D area/Water Surface"])
#     print(rslt["Results/Unsteady/Output/Output Blocks/DSS Hydrograph Output/Summary Output/2D Flow Areas/Perimeter"].keys())
#
# # Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series/2D Flow Areas/2D area/Water Surface
# # 2D Flow Areas/Perimeter 1/Water Surface
#     print(list(rslt.keys()))
#
#
# hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
#                   config.plan_filename)
# norm = hecmodel.get_normal_depth()
# print(f"norm{norm}")

#
# def update_datetime(start_date, start_time, end_date, end_time, comp_interval):
#     sim_date = f"Simulation Date={start_date},{start_time},{end_date},{end_time}\n"
#     comp_int = f"Computation Interval={comp_interval}\n"
#
#     with open(config.plan_filename, 'r', encoding='utf-8') as flow_plan:
#         lines = flow_plan.readlines()
#         lines[3] = sim_date
#         lines[32] = comp_int
#
#         print(lines)
#
# update_datetime(config.start_date, config.start_time, config.end_date, config.end_time, config.computation_interval)
#
#
# def run_model():
#     """
#         Runs the saved Hec-Ras project file and closes upon completion
#         -------
#         """
#     hec = win32com.client.Dispatch(f"RAS{config.hec_version}.HECRASController")
#     hec.ShowRas()  # show HEC-RAS window
#     # full filename of the RAS project
#     RASProject = os.path.join(os.getcwd(), config.prj_filename)
#     hec.Project_Open(RASProject)
#     # to be populated: number and list of messages, blocking mode
#     NMsg, TabMsg, block = None, None, True
#     # computations of the current plan
#     v1, NMsg, TabMsg, v2 = hec.Compute_CurrentPlan(NMsg, TabMsg, block)
#     hec.QuitRas()  # close HEC-RAS
#     del hec  # delete HEC-RAS controller
#
#     hec = win32com.client.Dispatch(f"RAS{config.hec_version}.HECRASController")
#     hec.Compute_CurrentPlan()
#
