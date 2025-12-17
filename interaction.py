
def search_player(network, player_name):
    """
    Interaction 1: Search for a player by name
    """
    results = network.searchPlayerByName(player_name)
    if not results:
        print(f"\nNo players found matching '{player_name}'")
        return []

    print(f"\nFound {len(results)} player(s) matching '{player_name}':")

    for i, player in enumerate(results, 1):
        print(f"{i}. {player.name} (ID: {player.id})")
        print(f"   Country: {player.country} | Hand: {player.hand}")
        partners = list(player.getConnections())
        print(f"   Partners: {len(partners)}")

    return results


def show_player_info(network, player_id):
    """
    Interaction 2: Display detailed information about a player
    """
    player = network.getPlayer(player_id)

    if not player:
        print(f"\nPlayer with ID '{player_id}' not found")
        return None

    partners = list(player.getConnections())

    print(f"PLAYER INFORMATION: {player.name}")

    print(f"Player ID:    {player.id}")
    print(f"Name:         {player.name}")
    print(f"Height:       {player.height} cm" if player.height else "Height:       Unknown")
    print(f"Country:      {player.country}")
    print(f"Birth Date:   {player.birthdate if player.birthdate else 'Unknown'}")
    print(f"Handedness:   {player.hand}")
    print(f"\nTotal Partners: {len(partners)}")

    if partners:
        print("\nPartners List:")
        partner_matches = []
        for partner in partners:
            matches = player.getPartnerMatches(partner)
            partner_matches.append((partner, len(matches)))
        partner_matches.sort(key=lambda x: x[1], reverse=True)

        for i, (partner, match_count) in enumerate(partner_matches[:10], 1):
            print(f"{i:2}. {partner.name:30} ({match_count} matches)")

        if len(partners) > 10:
            print(f"    ... and {len(partners) - 10} more partners")

    return player


def filter_network(network, year=None, surface=None):
    """
    Interaction 3: Filter network by year or surface
    """
    if year and surface:
        print(f"\nPlease filter by either year OR surface, not both")
        return []

    if not year and not surface:
        print(f"\nPlease specify either a year or surface to filter by")
        return []

    if year:
        partnerships = network.filterByYear(year)
        print(f"\nPartnerships active in {year}:")

    elif surface:
        partnerships = network.filterBySurface(surface)
        print(f"\nPartnerships on {surface} courts:")

    if not partnerships:
        print(f"No partnerships found for the specified filter")
        return []
    print(f"Found {len(partnerships)} partnership(s):")
    for i, (player1, player2) in enumerate(partnerships[:20], 1):
        print(f"{i:3}. {player1.name:30} -- {player2.name:30}")
    if len(partnerships) > 20:
        print(f"     ... and {len(partnerships) - 20} more partnerships")

    return partnerships


def show_centrality(network, top_n=10):
    """
    Interaction 4: Show most connected players (degree centrality)
    """
    centrality = network.getDegreeCentrality()

    print(f"\nTop {top_n} Most Connected Players (by number of partners):")
    print("="*70)
    print(f"{'Rank':<6} {'Player Name':<30} {'Partners':<10} {'Country':<8}")

    for i, (player, degree) in enumerate(centrality[:top_n], 1):
        print(f"{i:<6} {player.name:<30} {degree:<10} {player.country:<8}")

    return centrality[:top_n]

def get_year_input():
    """Get and validate year input from user"""
    while True:
        year_str = input("Enter year (2000-2024): ").strip()
        try:
            year = int(year_str)
            if 2000 <= year <= 2024:
                return year
            else:
                print("Year must be between 2000 and 2024")
        except ValueError:
            print("Please enter a valid year")

def get_surface_input():
    """Get and validate surface input from user"""
    valid_surfaces = ['hard', 'clay', 'grass', 'carpet']
    while True:
        surface = input("Enter surface (Hard/Clay/Grass/Carpet): ").strip().lower()
        if surface in valid_surfaces:
            return surface.capitalize()
        else:
            print(f"Invalid surface. Choose from: {', '.join(s.capitalize() for s in valid_surfaces)}")