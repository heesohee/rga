from .base_classes import PlotConfig
from .rga import calculate_growth_rates
from .utils import statsmodel_predict

import pandas as pd
import numpy as np
import datetime
import re

from statsmodels.stats.proportion import proportion_confint
from matplotlib.axes import Axes
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

pconf = PlotConfig(
    colors=["#0D4A70", "#67916E", "#1883C6", "#99D9A4", "#73071F", "#5D8CF0"],
    greys=["#151624", "#8C8C8C", "#BFBFBF"]
)

"""""""""""""""""""""
draw_proportion_line_plot
"""""""""""""""""""""
def draw_proportion_line_plot(
        ax: Axes,
        data: pd.DataFrame,
        generation_time,
        reproduction_number,
        start_date=datetime.datetime.strptime("2022-01-01", "%Y-%m-%d"),
        number_days=120,
        alpha=0.95,
        my_variant='new_variant',
        show_logistic_mle=True,
        show_logistic_ci=True,
        show_daily_points=True,
        show_daily_ci=True,
        show_legend=True,
        additional_legend_text=True
):
    """
    :param data: columns: date:datetime, year:int, week:int, t:int, region:str, cases:int, b117:int, original:int
    """
    growth = calculate_growth_rates(data, alpha, generation_time, reproduction_number)

    # Compute trajectories
    t_integer = np.array(range(number_days))
    t_date = [start_date + datetime.timedelta(days=x) for x in range(number_days)]
    model_pred = statsmodel_predict(growth.statsmodel_model, t_integer, alpha)

    # Draw
    proportion = data[my_variant] / data.sequenced 
    # proportion = data[my_variant] / (data[my_variant] + data.original) # sequenced (I wanna go home)
    with np.errstate(divide='ignore', invalid='ignore'):
        daily_ci = proportion_confint(data[my_variant], data.sequenced, alpha=1 - alpha, method="wilson")
        # daily_ci = proportion_confint(data[my_variant], data[my_variant] + data.original, alpha=1 - alpha, method="wilson") (I wanna go home)
    if show_logistic_mle:
        ax.plot(t_date, model_pred[0], label="Logistic fit", color=pconf.greys[0])
    if show_logistic_ci:
        ax.fill_between(t_date, model_pred[1], model_pred[0], color=pconf.greys[2], label="Confidence interval")
        ax.fill_between(t_date, model_pred[2], model_pred[0], color=pconf.greys[2])
    # if show_daily_ci:
    #     yerr = np.vstack((proportion - daily_ci[0],
    #                       daily_ci[1] - proportion))
    #     ax.errorbar(data.date, proportion, yerr=yerr, fmt="none", c=pconf.colors[0])
    
    if show_daily_points:
        ax.scatter(data.date, proportion, s=14, c=pconf.colors[1],
                   label=f"Estimated daily proportion of new variant", zorder=10)
    if show_legend:
        ax.legend(loc="upper center",
        bbox_to_anchor=(0.5, -0.15),
        fancybox=True, 
        ncol=1)
    
    if additional_legend_text:
        ax.text(1.05, 0.5, 
                additional_legend_text, 
                transform=ax.transAxes,
                fontsize=10, verticalalignment='center')
    
    ax.set_xlim(min(t_date), max(t_date))
#    ax.set_ylim(0, max(proportion)+0.02) # I wanna go home
#    ax.set_ylim(0, 100) # 241211
    ax.set_ylim(0, 1) # 241217
    ax.set_yticklabels([0, 20, 40, 60, 80, 100])  # 241217
    ax.set_ylabel("Proportion")

    locator = mdates.AutoDateLocator(minticks=5, maxticks=10)
    formatter = mdates.ConciseDateFormatter(locator)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(formatter)
    
    # 신뢰구간 확인
    # print(f'Probability: {model_pred[0]}')
    # print(f'Lower min: {min(model_pred[1])}, Lower max: {max(model_pred[1])}')
    # print(f'Upper min: {min(model_pred[2])}, Upper max: {max(model_pred[2])}')

"""""""""""""""""""""
_subplot
"""""""""""""""""""""
def _subplot(ax, 
             data,
             start_date, 
             show_legend, 
             my_reproduction_number,
             my_generation_time, 
             my_number_days,
             my_adv_ci):
    draw_proportion_line_plot(ax, 
                              data, 
                              generation_time=my_generation_time,
                              reproduction_number=my_reproduction_number, 
                              number_days=my_number_days, 
                              show_logistic_ci=True, 
                              show_daily_points=True, 
                              show_daily_ci=True,
                              start_date=start_date, 
                              show_legend=show_legend,
                              additional_legend_text=my_adv_ci)
