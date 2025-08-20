"""Launches Q2Dpy, and contains high order functions"""

import os
import random
import time

import geopandas as gpd
import numpy as np
import pandas as pd
import sambo
import scipy.optimize

import aquarius
import config
import n_adjuster
import shape_export
from model import HecRas
from objectivefun import obj_func
from reporting import hecras_calibration_report, hecras_indirectQ_report


def calc_obj_function(input_vals):
    """called by optimization algorythm. Launches RAS, interprets results, outputs objective function """
    # round inputs to 10^-6
    input_vals = [round(x, 6) for x in input_vals]
    # Initialize an existing HEC-RAS model
    hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                      config.plan_filename, config.lchdf_filename)
    # Convert Manning's n calibration parameters to binary encoded
    man_n_params_bn = hecmodel.string_to_binary(config.Man_n_params)

    if config.cal_observed is True:
        if config.cal_EG_slope is True:
            EG_params = config.FS_params
            if 'us_fs' in EG_params and 'ds_fs' in EG_params:
                us = input_vals[0]
                ds = input_vals[1]
                hecmodel.change_friction_slopes(us_norm=us, ds_norm=ds)
                input_vals = input_vals[2:]
            elif 'us_fs' in EG_params:
                us = input_vals[0]
                hecmodel.change_friction_slopes(us_norm=us)
                input_vals = input_vals[1:]
            elif 'ds_fs' in EG_params:
                ds = input_vals[0]
                hecmodel.change_friction_slopes(ds_norm=ds)
                input_vals = input_vals[1:]
        # Build Manning's n parameter dictionary
        new_n = hecmodel.assign_param_vals(input_vals, man_n_params_bn)
        # Update only the specified Manning's n region values with new values
        hecmodel.change_Base_Mannings(config.ghdf_filename, config.lchdf_filename, new_n)

    elif config.cal_indirect is True:
        if config.cal_EG_slope is True:
            EG_params = config.FS_params
            if 'us_fs' in EG_params and 'ds_fs' in EG_params:
                us = input_vals[0]
                ds = input_vals[1]
                hecmodel.change_friction_slopes(us_norm=us, ds_norm=ds)
                input_vals = input_vals[2:]
            elif 'us_fs' in EG_params:
                us = input_vals[0]
                hecmodel.change_friction_slopes(us_norm=us)
                input_vals = input_vals[1:]
            elif 'ds_fs' in EG_params:
                ds = input_vals[0]
                hecmodel.change_friction_slopes(ds_norm=ds)
                input_vals = input_vals[1:]
        # Build Manning's n parameter dictionary
        new_n = hecmodel.assign_param_vals(input_vals[:-1], man_n_params_bn)
        # Update only the specified Manning's n region values with new values
        hecmodel.change_Base_Mannings(config.ghdf_filename, config.lchdf_filename, new_n)
        # Update unsteady Q in HEC-RAS flowfile
        hecmodel.change_unsteady_flow(input_vals[-1])

    elif config.cal_indirect is False and config.cal_observed is False:
        if config.cal_EG_slope is True:
            EG_params = config.FS_params
            if 'us_fs' in EG_params and 'ds_fs' in EG_params:
                us = input_vals[0]
                ds = input_vals[1]
                hecmodel.change_friction_slopes(us_norm=us, ds_norm=ds)
            elif 'us_fs' in EG_params:
                us = input_vals[0]
                hecmodel.change_friction_slopes(us_norm=us)
            elif 'ds_fs' in EG_params:
                ds = input_vals[0]
                hecmodel.change_friction_slopes(ds_norm=ds)
        else:
            print("Give me some Direction Here")

    # Run RAS
    hecmodel.run_model()
    time.sleep(4)

    phdf = hecmodel.load_current_plan_results(config.phdf_filename)
    # get wse from last time step of simulation
    ras_wse = phdf[-1]
    # get Manning's n values for calibration parameters
    Man_tab = hecmodel.get_Mannings_calibration_regions(config.lchdf_filename)
    # Zone names
    ParamNames = hecmodel.binary_to_string([i[0] for i in Man_tab])
    # n values
    ParamVals = np.array([n[1] for n in Man_tab])
    if config.structures is True:
        ParamNames.append('Structures')
        if config.independent_structures is True:
            ParamVals = np.append(ParamVals, new_n[b'Structures'])
        else:
            ParamVals = np.append(ParamVals, new_n[b'Channel'])
    # Get upstream boundary condition inflow
    Qval = hecmodel.get_inflow()

    if config.batch_process is True:
        ras_wse_pnts = ras_wse[row['Cell_Index'].astype(int).tolist()]
        row['Modeled_WSE'] = ras_wse_pnts
        rmse = obj_func(row['Modeled_WSE'], row['Elev_m'])
        print(f"RMSE: {rmse}")
        print("")

        if not config.iterations_filename.is_file():
            it_df = pd.DataFrame(ParamVals.reshape(-1, len(ParamVals)), columns=ParamNames)
            last_iteration = it_df.index[-1]
            it_df['{0}'.format(config.Q_params[0])] = Qval[-1, 1]
            it_df['iteration'] = last_iteration + 1
            it_df['Obj_Func_Value'] = rmse
            it_df['Q(cfs)'] = row['Q(cfs)']
            it_df['Elev_m'] = row['Elev_m']
            it_df['Modeled_WSE'] = row['Modeled_WSE']

            it_df.to_csv(config.iterations_filename, index=False)
            # if it exists, open the table, append, and save it
        else:
            it_df = pd.read_csv(config.iterations_filename)
            last_iteration = it_df['iteration'].iloc[-1]
            appd_lst = ParamNames + ['{0}'.format(config.Q_params[0]), 'iteration', 'Obj_Func_Value', 'Q(cfs)',
                                     'Elev_m', 'Modeled_WSE']
            appd_vals = ParamVals.tolist() + [Qval[-1, 1], last_iteration + 1, rmse, row['Q(cfs)'], row['Elev_m'],
                                              row['Modeled_WSE']]
            appd_dict = dict(zip(appd_lst, appd_vals))
            appd_df = pd.DataFrame(appd_dict, index=[0])
            nw_it_df = pd.concat([it_df, appd_df], ignore_index=True)
            nw_it_df.to_csv(config.iterations_filename, index=False)

        return rmse

    else:
        # get water surface elevation data at reference points for model run
        ras_wse_pnts = ras_wse[Obs_df['Cell_Index'].astype(int).tolist()]
        # append to observation data frame
        Obs_df['Modeled_WSE'] = ras_wse_pnts
        # calculate objective function
        rmse = obj_func(Obs_df['Modeled_WSE'], Obs_df['Elev_m'])

    if config.verbose is True:
        # print(f"Modeled WSE's: {round(Obs_df['Modeled_WSE'][0], 4)}")
        # print(f"Observed WSE's: {round(Obs_df['Elev_m'][0], 3)}")
        print(f"RMSE: {rmse}")
        print("")

    # .csv that tracks model iteration, parameter values, and objective function
    # if it doesn't exist, initialize the dataframe
    if not config.iterations_filename.is_file():
        it_df = pd.DataFrame(ParamVals.reshape(-1, len(ParamVals)), columns=ParamNames)
        last_iteration = it_df.index[-1]
        it_df['{0}'.format(config.Q_params[0])] = Qval[-1, 1]
        it_df['iteration'] = last_iteration + 1
        it_df['Obj_Func_Value'] = rmse
        if config.cal_EG_slope is True:
            slopes = hecmodel.read_friction_slopes()
            it_df['us_fs'] = slopes[0]
            it_df['ds_fs'] = slopes[-1]
        it_df.to_csv(config.iterations_filename, index=False)
    # if it exists, open the table, append, and save it
    else:
        it_df = pd.read_csv(config.iterations_filename)
        last_iteration = it_df['iteration'].iloc[-1]
        if config.cal_EG_slope is True:
            slopes = hecmodel.read_friction_slopes()
            appd_lst = ParamNames + ['{0}'.format(config.Q_params[0]), 'us_fs', 'ds_fs', 'iteration', 'Obj_Func_Value']
            appd_vals = ParamVals.tolist() + [Qval[-1, 1], slopes[0], slopes[-1], last_iteration + 1, rmse]

        else:
            appd_lst = ParamNames + ['{0}'.format(config.Q_params[0]), 'iteration', 'Obj_Func_Value']
            appd_vals = ParamVals.tolist() + [Qval[-1, 1], last_iteration + 1, rmse]
        appd_dict = dict(zip(appd_lst, appd_vals))
        appd_df = pd.DataFrame(appd_dict, index=[0])
        nw_it_df = pd.concat([it_df, appd_df], ignore_index=True)
        nw_it_df.to_csv(config.iterations_filename, index=False)

    # archives wse profiles for each model run with additional cell information
    # if it doesn't exist, initialize it by creating the 1st entry
    if not config.wse_prof_filename.is_file():
        cell_df = Obs_df[['ID', 'Cell_Index', 'Channel_Distance', 'Elev_m']]
        cell_df.loc[:, 'I{0}'.format(last_iteration + 1)] = ras_wse_pnts
        cell_df.to_csv(config.wse_prof_filename, index=False)
    else:
        cell_df = pd.read_csv(config.wse_prof_filename)
        cell_df.loc[:, 'I{0}'.format(last_iteration + 1)] = ras_wse_pnts
        cell_df.to_csv(config.wse_prof_filename, index=False)

    return rmse


def optimize_model(initial_simplex=None):
    """Launches optimization algorithm to calibrate model"""

    if config.cal_observed is True:
        initial_values = []
        if config.cal_EG_slope is True:
            initial_values = config.friction_slope
        elif config.independent_structures is True:
            initial_values = []
            [initial_values.append(n) for n in config.Man_n_vals]
            initial_values.append(config.Man_n_vals[0])
        else:
            initial_values = config.Man_n_vals
    elif config.cal_indirect is True:
        initial_values = []
        if config.cal_EG_slope is True:
            initial_values = config.friction_slope
            [initial_values.append(n) for n in config.Man_n_vals]
            initial_values.append(config.Q_params_vals[0])
        elif config.independent_structures is True:
            initial_values = []
            [initial_values.append(n) for n in config.Man_n_vals]
            initial_values.append(config.Man_n_vals[0])
            initial_values.append(config.Q_params_vals[0])
        else:
            [initial_values.append(n) for n in config.Man_n_vals]
            initial_values.append(config.Q_params_vals[0])
    elif config.cal_EG_slope is True:
        initial_values = config.friction_slope
    else:
        print('No defined computational method')

    x0 = np.array(initial_values)
    print(f"Initial Values: {initial_values}")
    bounds = config.bounds
    print(f"Bounds: {bounds}")

    if config.algorythm.lower() == 'nelder-mead':
        if initial_simplex is None:
            result = scipy.optimize.minimize(calc_obj_function, x0, method='Nelder-Mead', bounds=bounds,
                                             options={'xatol': 1e-4,
                                                      'maxiter': config.max_runs,
                                                      'disp': True})
        else:
            result = scipy.optimize.minimize(calc_obj_function, x0, method='Nelder-Mead', bounds=bounds,
                                             options={'xatol': 1e-4,
                                                      'maxiter': config.max_runs,
                                                      'initial_simplex': i0_simp,
                                                      'disp': True})
        print(f"Nelder-Mead result: {result}")

    elif config.algorythm.lower() == 'sce-ua':
        if initial_simplex is None:
            result = sambo.minimize(calc_obj_function, initial_values, method='sceua', bounds=bounds,
                                    tol=1e-4, max_iter=config.max_runs, disp=True,
                                    kwargs={'n_complexes': 3,
                                            'complex_size': 2})
        else:
            result = sambo.minimize(calc_obj_function, initial_values, method='sceua', bounds=bounds,
                                    tol=1e-4, max_iter=config.max_runs, initial_simplex=i0_simp, disp=True,
                                    kwargs={'n_complexes': 3,
                                            'complex_size': 2})
        print(f"SCE-UA result: {result}")

    else:
        print("Invalid Optimization Algorithm")


def generate_ratingcurve(min_q=None, max_q=None, max_runs=None):
    """run's model given range of discharges, Outputs csv file of WSE & Q at the specified call location"""

    def run_ras_and_export(q_val):
        hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                          config.plan_filename, config.lchdf_filename)
        hecmodel.change_unsteady_flow(q_val)

        if config.adjust_n_rating is True:
            new_man = []
            for i in range(len(config.a)):
                n = n_adjuster.adjust_n(config.function_type[i], q_val, config.a[i], config.b[i])
                if config.max_n < config.min_n:
                    raise Exception("Minimum n-value is larger than Maximum n-Value")
                if n > config.max_n[i]:
                    n = config.max_n[i]
                if n < config.min_n[i]:
                    n = config.min_n[i]
                new_man.append(round(n, 6))

            hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                              config.plan_filename, config.lchdf_filename)
            man_n_params_bn = hecmodel.string_to_binary(config.n_regions)
            new_n = hecmodel.assign_param_vals(new_man, man_n_params_bn)
            hecmodel.change_Base_Mannings(config.ghdf_filename, config.lchdf_filename, new_n)

        # Run RAS
        hecmodel.run_model()

        phdf = hecmodel.load_current_plan_results(config.phdf_filename)
        # get last time step of simulation
        ras_wse = phdf[-1]
        # get water surface elevation data at reference points for model run
        ras_wse_pnts = ras_wse[Obs_df['Cell_Index'].astype(int).tolist()]
        ras_wse_pnts = ras_wse_pnts[0]
        print(f"WSE: {ras_wse_pnts}m")
        if config.export_shapefile is True:
            shape_export.export_shapefile()
            if config.export_geojsons is True:
                stage = ras_wse_pnts - config.gauge_el_NAVD88m
                stage_ft = stage / 0.3048
                shape_export.saveas_geojson(stage_ft)
        # archives wse profiles for each model run with additional cell information
        # if it doesn't exist, initialize it by creating the 1st entry
        if not config.rating_curve_filename.is_file():
            if config.adjust_n_rating is False:
                rc_df = pd.DataFrame(columns=['Elev_orif', 'WSE(m)', 'stage(m)', 'Q(m^3/s)', 'stage(ft)', 'Q(cfs)'])
                new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': round(ras_wse_pnts, 3),
                           'stage(m)': round((ras_wse_pnts - config.gauge_el_NAVD88m), 3), 'Q(m^3/s)': round(q_val, 3),
                           'stage(ft)': round((ras_wse_pnts - config.gauge_el_NAVD88m) * 3.2808, 3),
                           'Q(cfs)': round(q_val * 35.315, 1)}
                rc_df.loc[len(rc_df)] = new_row
                rc_df.to_csv(config.rating_curve_filename, index=False)
            else:
                rc_df = pd.DataFrame(columns=['Elev_orif', 'WSE(m)', 'stage(m)', 'Q(m^3/s)', 'stage(ft)', 'Q(cfs)'] +
                                             config.n_regions)
                new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': round(ras_wse_pnts, 3),
                           'stage(m)': round((ras_wse_pnts - config.gauge_el_NAVD88m), 3), 'Q(m^3/s)': round(q_val, 3),
                           'stage(ft)': round((ras_wse_pnts - config.gauge_el_NAVD88m) * 3.2808, 3),
                           'Q(cfs)': round(q_val * 35.315, 1)}
                appnd_dict = dict(zip(config.n_regions, new_man))
                new_row.update(appnd_dict)
                rc_df.loc[len(rc_df)] = new_row
                rc_df.to_csv(config.rating_curve_filename, index=False)
        else:
            rc_df = pd.read_csv(config.rating_curve_filename)
            new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': round(ras_wse_pnts, 3),
                       'stage(m)': round((ras_wse_pnts - config.gauge_el_NAVD88m), 3), 'Q(m^3/s)': round(q_val, 3),
                       'stage(ft)': round((ras_wse_pnts - config.gauge_el_NAVD88m) * 3.2808, 3),
                       'Q(cfs)': round(q_val * 35.315, 1)}
            if config.adjust_n_rating is True:
                appnd_dict = dict(zip(config.n_regions, new_man))
                new_row.update(appnd_dict)
            rc_df.loc[len(rc_df)] = new_row
            rc_df.to_csv(config.rating_curve_filename, index=False)

    if min_q:
        current_run = 1
        q_increment = (max_q - min_q) / max_runs
        while max_runs >= current_run:
            q = (current_run * q_increment) + min_q
            run_ras_and_export(q)
            current_run += 1
    else:
        qlist_df = pd.read_csv(config.q_list)
        q_list = qlist_df['Q(cfs)'].to_list()
        q_list = [round(q / 35.315, 3) for q in q_list]
        for q in q_list:
            run_ras_and_export(q)


# delete function after test
def generate_rating_from_list():
    """Run's model given list or range of discharges, Outputs csv file of WSE & Q at the specified call location"""
    qlist_df = pd.read_csv(config.q_list)
    q_list = qlist_df['Q(cfs)'].to_list()
    q_list = [round(q / 35.315, 3) for q in q_list]
    # stage_list = qlist_df['stage(ft)'].to_list()
    for q in q_list:
        hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                          config.plan_filename, config.lchdf_filename)
        hecmodel.change_unsteady_flow(q)

        if config.adjust_n_rating is True:
            new_man = []
            for i in range(len(config.a)):
                n = n_adjuster.adjust_n(config.function_type[i], q, config.a[i], config.b[i])
                if config.max_n < config.min_n:
                    raise Exception("Minimum n-value is larger than Maximum n-Value")
                if n > config.max_n[i]:
                    n = config.max_n[i]
                if n < config.min_n[i]:
                    n = config.min_n[i]
                new_man.append(round(n, 6))

            hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                              config.plan_filename, config.lchdf_filename)
            man_n_params_bn = hecmodel.string_to_binary(config.n_regions)
            new_n = hecmodel.assign_param_vals(new_man, man_n_params_bn)
            hecmodel.change_Base_Mannings(config.ghdf_filename, config.lchdf_filename, new_n)

        # Run RAS
        hecmodel.run_model()

        phdf = hecmodel.load_current_plan_results(config.phdf_filename)
        # get last time step of simulation
        ras_wse = phdf[-1]
        # get water surface elevation data at reference points for model run
        ras_wse_pnts = ras_wse[Obs_df['Cell_Index'].astype(int).tolist()]
        ras_wse_pnts = ras_wse_pnts[0]
        print(f"WSE: {ras_wse_pnts}m")
        if config.export_shapefile is True:
            shape_export.export_shapefile()
            if config.export_geojsons is True:
                stage = ras_wse_pnts - config.gauge_el_NAVD88m
                stage_ft = stage / 0.3048
                shape_export.saveas_geojson(stage_ft)
        # archives wse profiles for each model run with additional cell information
        # if it doesn't exist, initialize it by creating the 1st entry
        if not config.rating_curve_filename.is_file():
            if config.adjust_n_rating is False:
                rc_df = pd.DataFrame(columns=['Elev_orif', 'WSE(m)', 'stage(m)', 'Q(m^3/s)', 'stage(ft)', 'Q(cfs)'])
                new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': round(ras_wse_pnts, 3),
                           'stage(m)': round((ras_wse_pnts - config.gauge_el_NAVD88m), 3), 'Q(m^3/s)': round(q, 3),
                           'stage(ft)': round((ras_wse_pnts - config.gauge_el_NAVD88m) * 3.2808, 3),
                           'Q(cfs)': round(q * 35.315, 1)}
                rc_df.loc[len(rc_df)] = new_row
                rc_df.to_csv(config.rating_curve_filename, index=False)
            else:
                rc_df = pd.DataFrame(columns=['Elev_orif', 'WSE(m)', 'stage(m)', 'Q(m^3/s)', 'stage(ft)', 'Q(cfs)'] +
                                             config.n_regions)
                new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': round(ras_wse_pnts, 3),
                           'stage(m)': round((ras_wse_pnts - config.gauge_el_NAVD88m), 3), 'Q(m^3/s)': round(q, 3),
                           'stage(ft)': round((ras_wse_pnts - config.gauge_el_NAVD88m) * 3.2808, 3),
                           'Q(cfs)': round(q * 35.315, 1)}
                appnd_dict = dict(zip(config.n_regions, new_man))
                new_row.update(appnd_dict)
                rc_df.loc[len(rc_df)] = new_row
                rc_df.to_csv(config.rating_curve_filename, index=False)
        else:
            rc_df = pd.read_csv(config.rating_curve_filename)
            new_row = {'Elev_orif': config.gauge_el_NAVD88m, 'WSE(m)': round(ras_wse_pnts, 3),
                       'stage(m)': round((ras_wse_pnts - config.gauge_el_NAVD88m), 3), 'Q(m^3/s)': round(q, 3),
                       'stage(ft)': round((ras_wse_pnts - config.gauge_el_NAVD88m) * 3.2808, 3),
                       'Q(cfs)': round(q * 35.315, 1)}
            if config.adjust_n_rating is True:
                appnd_dict = dict(zip(config.n_regions, new_man))
                new_row.update(appnd_dict)
            rc_df.loc[len(rc_df)] = new_row
            rc_df.to_csv(config.rating_curve_filename, index=False)


def sim_event(inst_q):
    """Runs HecRas giving set of initial parameters"""
    if config.get_inst_q is True:
        q_val = aquarius.get_site_Q()
        if q_val == 0:
            raise ValueError("No site discharge data found")
    else:
        q_val = inst_q
    hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                      config.plan_filename, config.lchdf_filename)
    hecmodel.change_unsteady_flow(q_val)

    # Run RAS
    hecmodel.run_model()

    phdf = hecmodel.load_current_plan_results(config.phdf_filename)
    # get last time step of simulation
    ras_wse = phdf[-1]
    # get water surface elevation data at reference points for model run
    ras_wse_pnts = float(ras_wse[Obs_df['Cell_Index'].astype(int)])
    if config.export_shapefile is True:
        shape_export.export_shapefile()
        if config.export_geojsons is True:
            stage = ras_wse_pnts - config.gauge_el_NAVD88m
            stage_ft = stage / 0.3048
            shape_export.saveas_geojson(stage_ft)


def create_i0_simplex(i0_guess):
    """Creates initial Nelder-Mead Simplex from best guess given in config"""
    array_list = []
    temp_list = []
    for tup in range(0, len(i0_guess)):
        lwr_nval = i0_guess[tup][0]
        temp_list.append(lwr_nval)
    array_list.append(temp_list)
    temp_list = []

    if len(i0_guess) > 1:
        for i in range(0, (len(i0_guess) - 1)):
            for tup in range(0, len(i0_guess)):
                nval = round(random.uniform(i0_guess[tup][0], i0_guess[tup][1]), 3)
                temp_list.append(nval)
            array_list.append(temp_list)
            temp_list = []

    for tup in range(0, len(i0_guess)):
        upr_nval = i0_guess[tup][1]
        temp_list.append(upr_nval)
    array_list.append(temp_list)

    i0_simplex = np.array(array_list)
    # print(f"i0_simplex: {i0_simplex}")
    return i0_simplex


def get_cell_index():
    """Grabs the cell index from the exported model grid shapefile using given x-y coordinates"""
    fa_gdf = gpd.read_file(config.grid_filename)
    # get projection info of cell grid
    crs = fa_gdf.crs

    in_df = pd.read_csv(config.wse_filename)
    pts_array = gpd.points_from_xy(in_df['Easting'], in_df['Northing'], crs=crs)
    pts_gdf = gpd.GeoDataFrame(in_df, geometry=pts_array, crs=crs)
    overlay = fa_gdf.overlay(pts_gdf, how='intersection', keep_geom_type=False)
    overlay_cell_col = [col for col in overlay if col.startswith('Cell')]
    for index, row in in_df.iterrows():
        cell_val = overlay.loc[overlay['ID'] == row['ID'], overlay_cell_col[0]].values[0]
        in_df.at[index, 'Cell_Index'] = int(cell_val)

    try:
        in_df = in_df.drop(columns='geometry')
    except KeyError:
        pass
    in_df.to_csv(config.wse_filename, index=False)
    print("Cell Index Updated")


if __name__ == "__main__":
    if config.find_cell_index is True:
        get_cell_index()
    # Load measured WSE data
    Obs_df = pd.read_csv(config.wse_filename)

    if config.batch_process is True:
        # TODO:
        # only set up for cal obserbed initially
        # create batch output file of model iteration using last value, add wse profiles to it
        # could create an output for each code field in the input list
        pass

    if config.set_datetime is True:
        hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                          config.plan_filename, config.lchdf_filename)
        hecmodel.update_datetime()

    if config.set_friction_slope is True:
        hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                          config.plan_filename, config.lchdf_filename)
        hecmodel.change_friction_slopes(us_norm=config.friction_slope[0], ds_norm=config.friction_slope[-1])

    if config.cal_observed is True:
        hecmodel = HecRas(config.prj_filename, config.ghdf_filename, config.phdf_filename, config.flow_filename,
                          config.plan_filename, config.lchdf_filename)
        hecmodel.change_unsteady_flow(config.Q_params_vals)

    # set working directory
    os.chdir(config.output_directory)
    # run nelder-mead algorithm
    if config.cal_indirect or config.cal_observed or config.cal_EG_slope is True:
        # initiate simplex
        i0_simp = None
        if config.create_i0_simplex is True:
            i0_simp = create_i0_simplex(config.i0_guess)
            print(f"initial simplex: {i0_simp}")

        if config.batch_process is False:
            optimize_model(i0_simp)
        else:
            for index, row in Obs_df.iterrows():
                hecmodel.change_unsteady_flow([round(row['Q(cfs)'] / 35.315, 3)])
                optimize_model(i0_simp)
                if not config.batch_filename.is_file():
                    it_df = pd.read_csv(config.iterations_filename)
                    ref_df = pd.DataFrame(columns=it_df.columns)
                    out_df = pd.concat([ref_df, it_df.iloc[-1:]], ignore_index=True)
                    out_df.to_csv(config.batch_filename, index=False)
                    # if it exists, open the table, append, and save it
                else:
                    it_df = pd.read_csv(config.iterations_filename)
                    ref_df = pd.read_csv(config.batch_filename)
                    out_df = pd.concat([ref_df, it_df.iloc[-1:]], ignore_index=True)
                    out_df.to_csv(config.batch_filename, index=False)

    # option to generate hydrograph, currently only works by itself.
    if config.gen_ratecurv is True:
        if config.use_Q_list is False:
            generate_ratingcurve(config.min_q, config.max_q, config.q_divisions)
        else:
            generate_ratingcurve()
    elif config.sim_event is True:
        sim_event(config.max_q)

    # create calibration report
    if config.cal_indirect is True:
        hecras_indirectQ_report(config.output_directory, "HECRAS_Indirect_Report.ipynb")
    elif config.cal_observed is True:
        if config.batch_process is True:
            pass
        else:
            hecras_calibration_report(config.output_directory, "HECRAS_Calibration_Report.ipynb")
    elif config.gen_ratecurv is True:
        # generate hydrograph output based on specified manning's n and q range
        pass

############################################
