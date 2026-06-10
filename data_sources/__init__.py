from data_sources.nba       import NBADataSource
from data_sources.nfl       import NFLDataSource
from data_sources.f1        import F1DataSource
from data_sources.concerts  import ConcertsDataSource
from data_sources.world_cup import WorldCupDataSource

# Add new categories here — no other file needs to change.
REGISTRY: dict = {
    "nba":       NBADataSource(),
    "nfl":       NFLDataSource(),
    "f1":        F1DataSource(),
    "concerts":  ConcertsDataSource(),
    "world_cup": WorldCupDataSource(),
}

CATEGORY_LABELS = {
    "nba":       "NBA",
    "nfl":       "NFL",
    "f1":        "F1",
    "concerts":  "Concerts",
    "world_cup": "World Cup",
}
