import argparse

from statistics import Statistics
from player_reader import PlayerReader
from matchers import QueryBuilder
from query_parser import parse

def default_matcher():
    query = QueryBuilder()
    return (
        query
        .one_of(
            query.plays_in("PHI")
                .has_at_least(10, "assists")
                .has_fewer_than(10, "goals"),
            query.plays_in("EDM")
                .has_at_least(50, "points")
        )
        .build()
    )


def main():
    argument_parser = argparse.ArgumentParser()
    argument_parser.add_argument("query", nargs="?")
    args = argument_parser.parse_args()

    if args.query is None:
        matcher = default_matcher()
    else:
        try:
            matcher = parse(args.query)
        except ValueError as error:
            argument_parser.error(str(error))

    url = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players.txt"
    reader = PlayerReader(url)
    stats = Statistics(reader)

    for player in stats.matches(matcher):
        print(player)


if __name__ == "__main__":
    main()
