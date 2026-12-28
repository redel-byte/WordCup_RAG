from pathlib import Path



PDF_PATH = Path(__file__).parents[3] / "data" / "raw" / "FWC26regulationsEN.pdf"


if __name__ == "__main__":
    print(PDF_PATH,PDF_PATH.exists())