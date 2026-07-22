"""Curated domains the evidence-retrieval web search is biased toward.

Not an enforced allowlist (the search tool can still surface other domains
when nothing on this list is relevant) — it steers Claude's web_search
queries toward outlets with established editorial/fact-checking standards
rather than arbitrary web results.
"""

TRUSTED_NEWS_AND_FACT_CHECK_DOMAINS: list[str] = [
    # Wire services
    "reuters.com",
    "apnews.com",
    "afp.com",
    # Fact-checking organizations
    "snopes.com",
    "politifact.com",
    "factcheck.org",
    "fullfact.org",
    "africacheck.org",
    # Major broadcasters / newspapers with standards desks
    "bbc.com",
    "npr.org",
    "theguardian.com",
    "nytimes.com",
    "washingtonpost.com",
    "wsj.com",
    # Science / health authorities
    "who.int",
    "cdc.gov",
    "nasa.gov",
    "nature.com",
    "science.org",
    # Reference
    "wikipedia.org",
]
