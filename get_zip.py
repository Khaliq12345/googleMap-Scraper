import usaddress
import pandas as pd

df = pd.read_csv("./output_final.csv")


def get_zipcode(address: str):
    parsed_address = usaddress.parse(address)

    dict_parser = dict(parsed_address)
    for x in dict_parser:
        if dict_parser[x] == "AddressNumber":
            return x

zips = []
for address in df["scraped_address"]:
    if type(address) is not str:
        zips.append(None)
        continue
    zips.append(get_zipcode(address))

df["zipcode"] = zips

df.to_csv("clean_output.csv", index=False)
