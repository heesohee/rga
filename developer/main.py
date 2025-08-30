import argparse
import pandas as pd
import datetime
import re
import os
import sys
import matplotlib.pyplot as plt
from modules.prep import filtering_data, load_data_cases, load_data_variants, load_data, to_data_whole, join_dataset
from modules.plot import draw_proportion_line_plot, _subplot
from modules.rga import calculate_growth_rates, _row, generate_tbl_growth_rates

def RGA_final_output(input_file: str, 
                     output_csv: str, 
                     output_png: str, 
                     variant: str, 
                     generation: float,
                     reproduction: float):

    try:
        # ---- Prep
        ipdb_raw = pd.read_csv(input_file, index_col=0, low_memory=False, header=0, sep='\s+')
        my_variant = variant
        my_generation_time = float(generation)
        my_reproduction_number = float(reproduction)
        
        # ---- Date info 
        ipdb_raw['date'] = pd.to_datetime(ipdb_raw['date'])
        date_to = ipdb_raw[ipdb_raw['lineage'].str.startswith(my_variant)]['date'].max() 
        date_from = ipdb_raw['date'].min() 
        my_date_from = date_from.strftime("%Y-%m-%d")
        my_date_to = date_to.strftime("%Y-%m-%d")
        my_date = (date_to - date_from).days
        
        # ---- Data load 
        filtered_df, date_from = filtering_data(ipdb_raw, my_variant) 
        case_data = load_data_cases(filtered_df)
        var_data = load_data_variants(filtered_df, my_variant)
        data = load_data(ipdb_raw, my_variant) 
        data = join_dataset(to_data_whole(data))
        data.columns = ['date','t','cases','sequenced','new_variant','original']

        # ---- generate_tbl_growth_rates 
        rga = generate_tbl_growth_rates(data, 'South Korea', my_generation_time, my_reproduction_number)
        string = rga.iloc[0,3]
        numbers = re.findall(r'\d+\.?\d*', string)
        numbers = [float(num) * 100 for num in numbers]
        adv_ci_result = f"Current adv. {int(numbers[0])}%\nConfidence int. {int(numbers[1])}~{int(numbers[2])}%"

        # ---- generate_tbl_growth_rates (added)
        del rga['Region']
        rga = rga.T
        rga = rga.assign(
            RGA=rga[0].str.split(' ').str[0],
            min_CI = rga[0].str.split(' ').str[1].str.replace('[/[;]', '', regex=True),
            max_CI = rga[0].str.split(' ').str[-1].str.replace(']', '', regex=True)
        )
        del rga[0]
        rga.index = ['logistig growth rate','midpoint of the sigmoid','RGA in a discrete model','RGA in a continuous model']
        rga.to_csv(os.path.join(output_csv))

        # ---- Plotting
        my_number_days = (date_to - date_from).days 
        fig = plt.figure()
        ax = fig.add_subplot(111)
        _subplot(ax, 
                 data,
                 start_date=datetime.datetime.strptime(str(date_from), "%Y-%m-%d %H:%M:%S"), 
                 show_legend = 0 == 0,
                 my_reproduction_number=my_reproduction_number,
                 my_generation_time=my_generation_time, 
                 my_number_days = my_number_days,
                 my_adv_ci=adv_ci_result)
        ax.set_title(f'{my_variant} from {my_date_from} to {my_date_to}') 

        fig.tight_layout()

        # ---- Save the plot
        plt.savefig(os.path.join(output_png))
        plt.close(fig)

        print("Process completed successfully.")

    except ValueError as ve:
        print(f"ValueError: {ve}")
    except FileNotFoundError:
        print("Error: Input file not found. Please check the file path.")
    except pd.errors.EmptyDataError:
        print("Error: Input file is empty or improperly formatted.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Final output of relative growth analysis")
    parser.add_argument("-i", "--input_file", required=True, help="Input file path")
    parser.add_argument("-oc", "--output_csv", required=True, help="Output csv path")
    parser.add_argument("-op", "--output_png", required=True, help="Output png path")
    parser.add_argument("-v", "--variant", required=False, default='HK.3', help="Variant name")
    parser.add_argument("-g", "--generation", required=False, default=5.2, help="Generation time")
    parser.add_argument("-r", "--reproduction", required=False, default=1, help="Reproduction number")
    parser.add_argument("-rg", "--region", required=False, default='South Korea', help="Region")

    args = parser.parse_args()
    
    RGA_final_output(args.input_file, 
                     args.output_csv, 
                     args.output_png,
                     args.variant, 
                     args.generation, 
                     args.reproduction)
