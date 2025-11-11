import os, pandas as pd
from dotenv import load_dotenv
load_dotenv()

def get_sheet_rows():
    path_csv = os.path.join(os.getcwd(), "input.csv")
    path_xls = os.path.join(os.getcwd(), "input.xlsx")
    if os.path.exists(path_csv):
        df = pd.read_csv(path_csv)
    elif os.path.exists(path_xls):
        df = pd.read_excel(path_xls)
    else:
        raise FileNotFoundError("Provide input.csv or input.xlsx in project folder.")
    return df.fillna("").to_dict(orient="records")
