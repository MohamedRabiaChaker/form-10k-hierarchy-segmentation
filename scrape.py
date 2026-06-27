import logging
import re

import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

MONGODB_FORM10K = "https://www.sec.gov/Archives/edgar/data/1441816/000162828026016799/mdb-20260131.htm#iae57f39e30ca4315826475bbc0431bf6_16"
SNOWFLAKE_FORM10K = "https://www.sec.gov/Archives/edgar/data/1640147/000164014725000052/snow-20250131.htm#i33eda16a4c5144d6beb606fe6d5a2e98_28"


mongo_response = requests.get(
    MONGODB_FORM10K,
    headers={
        "User-Agent": "YourAppName your@email.com",
        "Accept-Encoding": "gzip, deflate",
    },
)


snowflake_response = requests.get(
    SNOWFLAKE_FORM10K,
    headers={
        "User-Agent": "YourAppName your@email.com",
        "Accept-Encoding": "gzip, deflate",
    },
)


def segment_filing(response):
    logger.info("*************** starting segmenting ***************")
    soup = BeautifulSoup(response.text, "html.parser")
    text = []
    for tag in soup.find_all("span"):
        text.append(tag.string)

    expression = re.compile(r"^(?i:Item) [1-9][0-9A-Z]*\. [A-Z].*")

    segments = []
    temp = {"title": "pre", "data": []}

    text = [x for x in text if x is not None]

    for st in text:
        if expression.search(st):
            segments.append(temp)
            temp = {"title": st, "data": []}
            continue
        temp["data"].append(st)
    segments.append(temp)

    segments = segments[len(segments) // 2 :]
    logger.info("Segments extraced: %s", len(segments))
    logger.info("Segment titles extracted %s", [seg["title"] for seg in segments])
    logger.info("*************** segmentation complete ***************")
    return segments


logger.info(
    "last element of snowflake segrmentaiton %s",
    segment_filing(snowflake_response)[-1].keys(),
)
