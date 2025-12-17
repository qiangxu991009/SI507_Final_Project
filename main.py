
from data_loader import load_matches_data, load_players_data
from network_builder import TennisNetwork
from interaction import (search_player, show_player_info, filter_network, show_centrality, get_year_input, get_surface_input)


def print_menu():
    """Display the main menu"""
    print("\n" + "="*70)
    print("ATP DOUBLES NETWORK - MAIN MENU")
    print("="*70)
    print("1. Search for a player by name")
    print("2. Show detailed player information (Complete step 1 first)")
    print("3. Filter partnerships by year or surface")
    print("4. Show most connected players (centrality)")
    print("5. Exit")
    print("="*70)

def main():
    """Main program loop"""
    print("\n" + "="*70)
    print("ATP TENNIS DOUBLES NETWORK ANALYZER")
    print("SI507 Final Project")
    print("="*70)

    # Load data
    print("\nLoading data...")
    try:
        matches_df = load_matches_data()
        players_df = load_players_data()
    except Exception as e:
        print(f"\n Error loading data: {e}")
        print("Please check that your data files are in the correct location.")
        return

    print("\nBuilding network...")
    try:
        network = TennisNetwork(matches_df, players_df)
    except Exception as e:
        print(f"\n Error building network: {e}")
        return

    while True:
        print_menu()
        choice = input("\nEnter your choice (1-5): ").strip()
        if choice == '1':
            # Search for player
            name = input("\nEnter player name to search: ").strip()
            if name:
                results = search_player(network, name)
                # Option to view details of found player
                if results and len(results) == 1:
                    view = input("\nView detailed information? (y/n): ").strip().lower()
                    if view == 'y':
                        show_player_info(network, results[0].id)
                elif results and len(results) > 1:
                    try:
                        choice_num = input(f"\nEnter number (1-{len(results)}) to view details, or press Enter to skip: ").strip()
                        if choice_num:
                            idx = int(choice_num) - 1
                            if 0 <= idx < len(results):
                                show_player_info(network, results[idx].id)
                    except ValueError:
                        pass

        elif choice == '2':
            print("\nPlease use option 1 to search for a player first.")
            print("You will be prompted to view detailed player information after the search.")

        elif choice == '3':
            print("\nFilter by:")
            print("1. Year")
            print("2. Surface")
            filter_choice = input("Enter choice (1-2): ").strip()

            if filter_choice == '1':
                year = get_year_input()
                filter_network(network, year=year)
            elif filter_choice == '2':
                surface = get_surface_input()
                filter_network(network, surface=surface)
            else:
                print("Invalid choice")

        elif choice == '4':
            try:
                top_n = input("\nHow many top players to show? (default 10): ").strip()
                n = int(top_n) if top_n else 10
                show_centrality(network, top_n=n)
            except ValueError:
                show_centrality(network, top_n=10)

        elif choice == '5':
            print("\n" + "="*70)
            print("Thank you for using ATP Doubles Network Analyzer!")
            print("="*70 + "\n")
            break

        else:
            print("\n  Invalid choice. Please enter a number between 1 and 5.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()