import requests

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# Create an HTTP session with retry configuration
def create_http_session():

    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=1,
        status_forcelist=[
            429,
            500,
            502,
            503,
            504
        ],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
        raise_on_status=False
    )

    adapter = HTTPAdapter(
        max_retries=retry_strategy
    )

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


# Reusable HTTP GET function
def get_request(url, params=None, timeout=10):

    with create_http_session() as session:

        response = session.get(
            url,
            params=params,
            timeout=timeout
        )

        response.raise_for_status()

        return response