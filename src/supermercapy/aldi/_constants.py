"""hosts, the public search key, and the index names the aldi site reads."""

from __future__ import annotations

SITE_URL = "https://www.aldi.es"
ALGOLIA_URL = "https://l9knu74io7-dsn.algolia.net"
ALGOLIA_APP_ID = "L9KNU74IO7"
# the search-only key the site's own search sends from the browser, in plain
# text in its javascript and in the x-algolia-api-key parameter of its algolia
# requests. it identifies the public storefront, not a person, and can only
# search and read records. pinned rather than read from the site at run time:
# that would cost a page and every script it loads per client, and the scripts
# hold a second key the pages never send, so a client could not tell which one
# to take. a rejected key fails loudly with AuthenticationError, and the live
# tests check the site's scripts still carry this one and no unknown one.
ALGOLIA_API_KEY = "ce57ef9c77d20011a2f2ac9e5ea19b39"
INDEX_TEMPLATE = "an_prd_es_es_{region}_products2"
MAX_PAGE_SIZE = 1000
