from .base_classes import GrowthNumbers, ConfidenceInterval
from .utils import statsmodel_fit

import pandas as pd
import numpy as np

"""""""""""""""""""""
calculate_growth_rates
"""""""""""""""""""""
def calculate_growth_rates(
        data: pd.DataFrame,
        alpha: float,
        generation_time: float,
        reproduction_number: float
) -> GrowthNumbers:
    """
    Computes the growth rates from time series data assuming a logistic curve.

    :param data: columns: t:int, b117:int, original:int
    :param alpha:
    :param generation_time:
    :returns:
    """
    data.sequenced = data.sequenced.astype(np.int64) # 전체 변이 발생빈도
    data.new_variant = data.new_variant.astype(np.int64) # 신종변이 발생빈도  
    data.original = data.original.astype(np.int64) # 전체 변이 발생빈도 - 신종변이 발생빈도

    return statsmodel_fit(alpha, data.t, data.new_variant, data.sequenced, generation_time, reproduction_number)
    
"""""""""""""""""""""
_row
"""""""""""""""""""""
def _row(data, region, generation_time, reproduction_number):
        g = calculate_growth_rates(data, 0.95, 
                                   generation_time, 
                                   reproduction_number)
        return {
            "Region": region,
            "$a$": "{:.2f} [{:.2f}; {:.2f}]".format(g.a_mle, g.a_ci.lower, g.a_ci.upper),
            "$t_0$": "{:.0f} [{:.0f}; {:.0f}]".format(g.t0_mle, g.t0_ci.lower, g.t0_ci.upper),
            "$f_d$": "{:.2f} [{:.2f}; {:.2f}]".format(g.fd_mle, g.fd_ci.lower, g.fd_ci.upper),
            "$f_c$": "{:.2f} [{:.2f}; {:.2f}]".format(g.fc_mle, g.fc_ci.lower, g.fc_ci.upper)
        }
    
"""""""""""""""""""""
generate_tbl_growth_rates
"""""""""""""""""""""
def generate_tbl_growth_rates(data, region, generation_time, reproduction_number) -> pd.DataFrame:
    # (1) Region 상관없이 나라 전체에서
    table = []
    table.append(_row(data, "South Korea", generation_time, reproduction_number))
                     #join_dataset(to_data_whole(load_data(ipdb_df, my_variant))), 
    
    # (2) Regions 별로
    # for region, d in to_data_regions(load_data(ipdb_df, my_variant)):
    #     table.append(_row(join_dataset(d),
    #                       region,
    #                       generation_time,
    #                       reproduction_number))
        
    df = pd.DataFrame(table)

    return df