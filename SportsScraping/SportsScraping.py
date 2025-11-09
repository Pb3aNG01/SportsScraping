from turtle import st
import requests
import datetime
from bs4 import BeautifulSoup
import os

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

def printTable(headers, rows) -> str:
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i >= len(col_widths):
                col_widths.append(len(cell))
            else:
                col_widths[i] = max(col_widths[i], len(cell))

    header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    separator = "-" * len(header_line)

    lines = [header_line, separator]
    for row in rows:
        lines.append(" | ".join(cell.ljust(col_widths[i]) for i, cell in enumerate(row)))

    return "\n".join(lines)

def saveStats(url, leaguename, date):
    val = input("Do you want to save the stats to a file? (y/n): ")
    if val.lower() != 'y':
        return
    else:
        if os.path.exists(f"{leaguename}_standings_{date}.txt"):
            with open(f"{leaguename}_standings_{date}.txt", "w") as f:
                if leaguename == "NFL":
                    f.write(fetchNFLStandings())
                    print(f"File successfully overwritten: {leaguename}_standings_{date}.txt")
                else:
                    f.write(fetchSoccerStandings(url))
                    print(f"File successfully overwritten: {leaguename}_standings_{date}.txt")
        else:
            with open(f"{leaguename}_standings_{date}.txt", "x") as f:
                if leaguename == "NFL":
                    f.write(fetchNFLStandings())
                    print(f"File successfully created: {leaguename}_standings_{date}.txt")
                else:
                    f.write(fetchSoccerStandings(url))
                    print(f"File successfully created: {leaguename}_standings_{date}.txt")

def fetchSoccerStandings(url) -> str:
    r = requests.get(url)

    if r.status_code != 200:
        return f"Failed to fetch page, status code: {r.status_code}"

    soup = BeautifulSoup(r.content, 'html.parser')
    standings = soup.find('table', class_='sdc-site-table')
    last_checked_el = soup.find('span', class_='sdc-site-table__last-updated')
    last_checked = last_checked_el.text.strip() if last_checked_el else ""

    # Prepare headers and data rows
    headers = ["Pos", "Team", "P", "W", "D", "L", "PF", "PA", "GD", "Pts"]
    rows = parseTable(standings, 10)

    table_str = printTable(headers, rows)

    output_parts = []
    if last_checked:
        output_parts.append(last_checked)
    output_parts.append(table_str)
    return "\n".join(output_parts)

def fetchNFLStandings() -> str:
    url = "https://www.foxsports.com/nfl/standings?type=conference"
    r = requests.get(url)

    if r.status_code != 200:
        return f"Failed to fetch page, status code: {r.status_code}"

    soup = BeautifulSoup(r.content, 'html.parser')
    AFCstandings = soup.find('table', class_='data-table', id='live-standings-table-0')
    NFCstandings = soup.find('table', class_='data-table', id='live-standings-table-1')

    headers = ["Pos", "Team", "WLT", "PCT", "PF", "PA", "Home", "Away", "CONF", "DIV", "Streak"]

    conferences = [("AFC", AFCstandings), ("NFC", NFCstandings)]
    conf_rows = {}

    for conf_name, table in conferences:
        conf_rows[conf_name] = parseTable(table, 11)

    parts = ["Website fetched successfully!", ""]
    parts.append("AFC Standings:")
    parts.append(printTable(headers, conf_rows.get("AFC", [])))
    parts.append("")
    parts.append("NFC Standings:")
    parts.append(printTable(headers, conf_rows.get("NFC", [])))

    return "\n".join(parts)

def main():
    print("\n1. UEFA Champions League \n2. La Liga \n3. Premier League \n4. Serie A \n5. NFL \nq. Quit program")
    val = input("Select the league to fetch standings: ")
    tdate = datetime.date.today()

    match val:
        case "1":
            saveStats("https://www.skysports.com/champions-league-table", "UEFA_Champions_League", tdate)
            print("\nUEFA Champions League Standings")
            print(fetchSoccerStandings("https://www.skysports.com/champions-league-table"))
        case "2":
            saveStats("https://www.skysports.com/la-liga-table", "La_Liga", tdate)
            print("\nLa Liga Standings")
            print(fetchSoccerStandings("https://www.skysports.com/la-liga-table"))
        case "3":
            saveStats("https://www.skysports.com/premier-league-table", "Premier_League", tdate)
            print("\nPremier League Standings")
            print(fetchSoccerStandings("https://www.skysports.com/premier-league-table"))
        case "4":
            saveStats("https://www.skysports.com/serie-a-table", "Serie_A", tdate)
            print("\nSerie A Standings")
            print(fetchSoccerStandings("https://www.skysports.com/serie-a-table"))
        case "5":
            saveStats("", "NFL", tdate)
            print(fetchNFLStandings())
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