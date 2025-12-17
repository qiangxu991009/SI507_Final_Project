
class Vertex:
    """Represents a vertex (node) in the graph"""

    def __init__(self, key):
        self.id = key
        self.connectedTo = {}

    def addNeighbor(self, nbr, weight=0):
        """Add a connection to another vertex"""
        self.connectedTo[nbr] = weight

    def getId(self):
        """Return the id of this vertex"""
        return self.id

    def getWeight(self, nbr):
        """Return the weight of the edge to neighbor"""
        return self.connectedTo[nbr]

    def getConnections(self):
        """Return all vertices connected to this vertex"""
        return self.connectedTo.keys()

    def __str__(self):
        """String representation of vertex"""
        return str(self.id) + ' is connected to ' + str([x.id for x in self.connectedTo])


class Graph:
    """Represents a graph structure"""

    def __init__(self):
        self.vertList = {}
        self.numVertices = 0

    def addVertex(self, key):
        """Add a new vertex to the graph"""
        self.numVertices = self.numVertices + 1
        newVertex = Vertex(key)
        self.vertList[key] = newVertex
        return newVertex

    def getVertex(self, n):
        """Return vertex object for key n"""
        if n in self.vertList:
            return self.vertList[n]
        else:
            return None

    def __contains__(self, n):
        """Check if vertex n is in graph"""
        return n in self.vertList

    def addEdge(self, f, t, weight=0):
        """Add edge from vertex f to vertex t with weight"""
        if f not in self.vertList:
            self.addVertex(f)
        if t not in self.vertList:
            self.addVertex(t)
        self.vertList[f].addNeighbor(self.vertList[t], weight)

    def getVertices(self):
        """Return all vertex keys"""
        return self.vertList.keys()

    def __iter__(self):
        """Make graph iterable"""
        return iter(self.vertList.values())


class Player(Vertex):
    """
    Represents a tennis player
    """

    def __init__(self, player_id):
        super().__init__(player_id)
        self.name = "Unknown"
        self.height = None
        self.country = "Unknown"
        self.birthdate = None
        self.hand = "Unknown"
        self.partnerMatches = {}

    def addPartnerMatch(self, partner, match_info):
        """Add a match with a specific partner"""
        if partner not in self.partnerMatches:
            self.partnerMatches[partner] = []
        self.partnerMatches[partner].append(match_info)

    def getPartnerMatches(self, partner):
        """Get all matches with a specific partner"""
        return self.partnerMatches.get(partner, [])

    def __str__(self):
        """String representation of player"""
        partners = [p.id for p in self.connectedTo.keys()]
        return f"{self.name} (ID: {self.id}) - {len(partners)} partners"


class TennisNetwork(Graph):
    """ATP Doubles Partnership Network
    Nodes: players
    Edges: partnerships in matches
    """

    def __init__(self, matches_df, players_df):
        super().__init__()
        self.matches = matches_df
        self.players = players_df
        self._build_graph()

    def _build_graph(self):
        """Build the partnership network from matches data"""
        print("Building network...")

        print("Adding players...")
        for idx, player_row in self.players.iterrows():
            player_id = player_row['player_id']
            if player_id not in self.vertList:
                self.numVertices += 1
                newPlayer = Player(player_id)
                self.vertList[player_id] = newPlayer

                newPlayer.name = f"{player_row['name_first']} {player_row['name_last']}"
                newPlayer.height = player_row.get('height')
                newPlayer.country = player_row.get('ioc', 'Unknown')
                newPlayer.birthdate = player_row.get('dob')
                newPlayer.hand = player_row.get('hand', 'Unknown')

        print("Adding partnerships...")
        for idx, match in self.matches.iterrows():
            try:
                winner1_id = match['winner1_id']
                winner2_id = match['winner2_id']
                loser1_id = match['loser1_id']
                loser2_id = match['loser2_id']

                match_data = {
                    'year': str(match['tourney_date'])[:4],
                    'surface': match.get('surface', 'Unknown'),
                    'tourney': match.get('tourney_name', 'Unknown')
                }

                self._add_partnership(winner1_id, winner2_id, match_data)
                self._add_partnership(loser1_id, loser2_id, match_data)

            except (KeyError, TypeError):
                continue

        print(f"Network built: {self.numVertices} players, {self._count_edges()} partnerships")

    def _add_partnership(self, player1_id, player2_id, match_info):
        """Add partnership edge between two players"""
        if player1_id not in self.vertList:
            self.numVertices += 1
            newPlayer = Player(player1_id)
            self.vertList[player1_id] = newPlayer
        if player2_id not in self.vertList:
            self.numVertices += 1
            newPlayer = Player(player2_id)
            self.vertList[player2_id] = newPlayer

        player1 = self.vertList[player1_id]
        player2 = self.vertList[player2_id]

        player1.addNeighbor(player2)
        player2.addNeighbor(player1)

        player1.addPartnerMatch(player2, match_info)
        player2.addPartnerMatch(player1, match_info)

    def _count_edges(self):
        """Count total partnerships"""
        count = 0
        for player in self.vertList.values():
            count += len(list(player.getConnections()))
        return count // 2

    def searchPlayerByName(self, name):
        """Search for players by name"""
        name_lower = name.lower()
        results = []
        for player in self.vertList.values():
            if name_lower in player.name.lower():
                results.append(player)
        return results

    def getPlayer(self, player_id):
        """Get player by ID"""
        return self.getVertex(player_id)

    def getPlayerInfo(self, player_id):
        """Get player info as dictionary"""
        player = self.getVertex(player_id)
        if not player:
            return None

        return {
            'name': player.name,
            'height': player.height,
            'country': player.country,
            'birthdate': player.birthdate,
            'hand': player.hand,
            'partners': list(player.getConnections())
        }

    def filterByYear(self, year):
        """Get partnerships in a specific year"""
        results = []
        visited = set()

        for player in self.vertList.values():
            for partner in player.getConnections():
                pair = tuple(sorted([player.id, partner.id]))
                if pair in visited:
                    continue

                matches = player.getPartnerMatches(partner)
                for match in matches:
                    if match.get('year') == str(year):
                        results.append((player, partner))
                        visited.add(pair)
                        break

        return results

    def filterBySurface(self, surface):
        """Get partnerships on a specific surface"""
        results = []
        visited = set()
        surface_lower = surface.lower()

        for player in self.vertList.values():
            for partner in player.getConnections():
                pair = tuple(sorted([player.id, partner.id]))
                if pair in visited:
                    continue

                matches = player.getPartnerMatches(partner)
                for match in matches:
                    if match.get('surface', '').lower() == surface_lower:
                        results.append((player, partner))
                        visited.add(pair)
                        break

        return results

    def getDegreeCentrality(self):
        """Calculate degree centrality for all players"""
        centrality = []
        for player in self.vertList.values():
            degree = len(list(player.getConnections()))
            centrality.append((player, degree))

        centrality.sort(key=lambda x: x[1], reverse=True)
        return centrality