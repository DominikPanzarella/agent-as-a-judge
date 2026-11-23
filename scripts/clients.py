"""The two API clients: OpenRouter for the coder, OpenAI for the judge.

The keys come from .env (copy .env.example); they are never printed.
"""
import os

from dotenv import load_dotenv
from openai import OpenAI

from paths import ROOT

OPENROUTER_URL = "https://openrouter.ai/api/v1"
MAX_RETRIES = 5


def load_keys():
    """Put the keys of .env in the environment, where the clients and the budget read them."""
    load_dotenv(ROOT / ".env")


def openrouter():
    """The coder's client. OpenRouter speaks the OpenAI API."""
    load_keys()
    return OpenAI(api_key=os.environ["OPENROUTER_API_KEY"], base_url=OPENROUTER_URL, max_retries=MAX_RETRIES)


def openai():
    """The judge's client."""
    load_keys()
    return OpenAI(api_key=os.environ["OPENAI_API_KEY"], max_retries=MAX_RETRIES)
