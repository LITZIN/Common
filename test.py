from bs4 import BeautifulSoup as bs
import requests
import pandas as pd
import re
from io import StringIO
import FinanceDataReader as fdr


def return_url_xml(url):
    res = requests.get(url)
    res.raise_for_status()

    soup = bs(res.text, "lxml")

    return soup


def div_null(div):
    if div == None:
        dvr = 0.00
    else:
        dvr = div.get_text()

    return dvr


def to_int(ms_link):
    amt = str(ms_link.replace("\t", "").replace("\n", ""))

    if amt.find("조") >= 0:
        amt = amt.split("조")
        amt_head = amt[0].replace(",", "")
        amt_tail = amt[1].replace(",", "").zfill(4)

        amt = int(amt_head + amt_tail)
    else:
        amt = int(amt.replace(",", ""))

    return amt

def get_financial_statements(code):
    re_enc = re.compile("encparam: '(.*)'", re.IGNORECASE)
    re_id = re.compile("id: '([a-zA-z0-9])*' ?", re.IGNORECASE)

    url = "http://companyinfo.stock.naver.com/v1/company/c1010001.aspx?cmp_cd={}".format(code)
    html = requests.get(url).text
    encparam = re_enc.search(html).group(1)
    encid = re_id.search(html).group(1)

    url = "http://companyinfo.stock.naver.com/v1/company/ajax/cF1001.aspx?cmp_cd={}&fin_typ=0&freq_typ=A&encparam={}&id={}" \
        .format(code, encparam, encid)
    headers = {"Referer": "HACK"}
    html = requests.get(url, headers=headers).text

    dfs = pd.read_html(StringIO(html))

    df = dfs[1]["분기분기컨센서스보기"]
    df.index = dfs[1]["주요재무정보"].values.flatten()
    # df = df.loc["매출액"]
    # df.index = df.index.str[:7]

    fs = {"sales": df.loc["매출액"].iloc[len(df.loc["매출액"]) - 2], "profit": df.loc["영업이익"].iloc[len(df.loc["영업이익"]) - 2], "pr": df.loc["영업이익률"].iloc[len(df.loc["영업이익률"]) - 2]}
    # print(df.loc["매출액"].iloc[len(df.loc["매출액"]) - 2])
    # print(df.loc["영업이익"].iloc[len(df.loc["영업이익"]) - 2])
    # print(df.loc["영업이익률"].iloc[len(df.loc["영업이익률"]) - 2])

    return fs #df.to_dict()


if __name__ == "__main__":
    df_kospi = fdr.StockListing("KOSPI")
    print(df_kospi[["Code", "Name"]].head())

    df = pd.DataFrame(columns=["code", "name", "market_sum", "sales", "profit", "pr", "dvr"])

    for page in range(1, 21):
        url = "https://finance.naver.com/sise/entryJongmok.naver?type=KPI200&page={}".format(page)
        soup = return_url_xml(url)

        tickers = soup.find_all("td", attrs={"class": "ctg"})

        for ticker in tickers:
            ticker_link = ticker.a["href"]

            code = str(ticker_link[ticker_link.find('=') + 1:len(ticker_link)])
            name = ticker.get_text()

            new_df = pd.DataFrame({"code": [code], "name": [name]})
            df = pd.concat([df, new_df])

    for code in df["code"]:
        url = "https://finance.naver.com/item/main.naver?code={}".format(code)
        soup = return_url_xml(url)

        dvr_link = soup.find("em", attrs={"id": "_dvr"})
        ms_link = soup.find("em", attrs={"id": "_market_sum"}).get_text()

        dvr = div_null(dvr_link)
        market_sum = to_int(ms_link)

        fs = get_financial_statements(code)

        df.loc[df["code"] == code, "market_sum"] = market_sum
        df.loc[df["code"] == code, "sales"] = fs["sales"]
        df.loc[df["code"] == code, "profit"] = fs["profit"]
        df.loc[df["code"] == code, "pr"] = fs["pr"]
        df.loc[df["code"] == code, "dvr"] = dvr

    print(df)
