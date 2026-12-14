from urllib import request
from player import Player
import json

class PlayerReader:
    def __init__(self, url):
        self._url = url

    def get_players(self):
        with request.urlopen(self._url) as players_file:
            player_data = json.load(players_file)

        return [
            Player(
                player["name"],
                player["team"],
                int(player["goals"]),
                int(player["assists"]),
            )
            for player in player_data
        ]
        
