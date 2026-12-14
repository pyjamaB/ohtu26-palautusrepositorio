from mcp.server import MCPServer
from statistics import Statistics
from player_reader import PlayerReader
from query_parser import parse
from pathlib import Path

URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players"
stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")

LOG_FILE = Path(__file__).parent.parent / "mcp.log"

def log(message: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        print(message, file=f)


@mcp.tool()
def top_scorers(how_many: int) -> list[str]:
    """Return the players with the most points in the NHL 2024-25 season."""
    return [str(player) for player in stats.top_scorers(how_many)]

@mcp.tool()
def team_players(team: str) -> list[str]:
    """..."""
    log(f"team_players(team={team!r})")
    """Return the players belonging to the given NHL team."""
    return [str(player) for player in stats.team(team)]

@mcp.tool()
def query_players(query: str) -> str:
    """Return players matching the supplied NHL query."""
    matcher = parse(query)
    players = stats.matches(matcher)

    return "\n".join(str(player) for player in players)


if __name__ == "__main__":
    mcp.run()