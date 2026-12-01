from urllib.request import urlopen, Request
import requests
from bs4 import BeautifulSoup
base_url = "https://www.fia.com/"
url = base_url + "documents/championships/fia-formula-one-world-championship-14"

req = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
webpage = urlopen(req).read()

soup = BeautifulSoup(webpage, "html.parser")
pdf_links = soup.select("a[href$='.pdf']")
for link in pdf_links:
    download = link.get('href')
    print(f"{download=}")
    file_name = "data/pdfs/" + download.split("/")[-1]
    response = requests.get(base_url + download, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    print(response)
    if response.status_code == 200:
        with open(file_name, "wb") as fp:
            fp.write(response.content)