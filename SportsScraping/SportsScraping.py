from turtle import st
import requests
import datetime 
from bs4 import BeautifulSoup

def parseTable(table, cell_len):
    rows = []
    if not table:
        return rows
    for tbody in table.find_all('tbody'):
        for tr in tbody.find_all('tr'):
            cells = tr.find_all('td')
            if len(cells) < cell_len:
                continue
            # extract first 'celllen' columns consistently
            row_values = [cells[i].text.strip() for i in range(cell_len)]
            rows.append(row_values)
        return rows

def printTable(headers, rows):
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(cell))

    header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    print(header_line)
    print("-" * len(header_line))

    for row in rows:
        print(" | ".join(cell.ljust(col_widths[i]) for i, cell in enumerate(row)))

def fetchSoccerStandings(url):
    r = requests.get(url)

    if r.status_code == 200:
        soup = BeautifulSoup(r.content, 'html.parser')
        standings = soup.find('table', class_='sdc-site-table')
        last_checked = soup.find('span', class_='sdc-site-table__last-updated').text.strip()

        # Prepare headers and data rows
        headers = ["Pos", "Team", "P", "W", "D", "L", "PF", "PA", "GD", "Pts"]
        rows = parseTable(standings,10)

        print(last_checked)
        printTable(headers, rows)
    else:
        print(f"Failed to fetch page, status code: {r.status_code}")

def fetchNFLStandings():
    url = "https://www.foxsports.com/nfl/standings?type=conference"
    r = requests.get(url)

    if r.status_code == 200:
        print("Website fetched successfully!")
        soup = BeautifulSoup(r.content, 'html.parser')
        AFLstandings = soup.find('table', class_='data-table', id='live-standings-table-0')
        NFCstandings = soup.find('table', class_='data-table', id='live-standings-table-1')

        headers = ["Pos", "Team", "WLT", "PCT", "PF", "PA", "Home", "Away", "CONF", "DIV", "Streak"]
       
        conferences = [("AFC", AFLstandings), ("NFC", NFCstandings)]
        conf_rows = {}

        for conf_name, table in conferences:
            conf_rows[conf_name] = parseTable(table,11)

        print("\nAFC Standings:")
        printTable(headers, conf_rows.get("AFC", []))

        print("\nNFC Standings:")
        printTable(headers, conf_rows.get("NFC", []))
    else:
        print(f"Failed to fetch page, status code: {r.status_code}")

def main():
    print("\n1. UEFA Champions League \n2. La Liga \n3. Premier League \n4. Serie A \n5. NFL")
    val = input("Select the league to fetch standings: ")

    match val:
        case "1":
            print("\nUEFA Champions League Standings")
            fetchSoccerStandings("https://www.skysports.com/champions-league-table")
        case "2":
            print("\nLa Liga Standings")
            fetchSoccerStandings("https://www.skysports.com/la-liga-table")
        case "3":
            print("\nPremier League Standings")
            fetchSoccerStandings("https://www.skysports.com/premier-league-table")
        case "4":
            print("\nSerie A Standings")
            fetchSoccerStandings("https://www.skysports.com/serie-a-table")
        case "5":
            fetchNFLStandings()
        case "q":
            print("Exiting program.")
            exit()
        case _:
            print("\nInvalid league selection.")

# Make function to grab upcoming games for each league within a week??

if __name__ == "__main__":
    while True:
        main()
        again = input("Do you want to check another league? (y/n): ")
        if again.lower() != 'y':
            print("Exiting program.")
            break