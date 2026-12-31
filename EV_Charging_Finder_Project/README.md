# VoltWay — Smart EV Charging Station Finder

A Flask + SQLite + Leaflet web application prototype for discovering EV charging stations.

## Features
- User registration and login (passwords are hashed)
- Interactive OpenStreetMap map with demo station markers
- Search by station, address, or connector
- Filter by availability status and connector type
- Browser geolocation and approximate distance calculation
- Admin page to add stations
- Responsive desktop/mobile interface

## Requirements
- Python 3.10+
- Internet connection for map tiles and Google Fonts (the application itself runs locally)

## Run on Windows (VS Code terminal)
1. Extract the ZIP.
2. Open the `EV_Charging_Finder` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:
   `py -m venv .venv`
5. Activate it:
   PowerShell: `.\.venv\Scripts\Activate.ps1`
   If PowerShell blocks activation, use Command Prompt:
   `.venv\\Scripts\\activate.bat`
6. Install dependencies:
   `py -m pip install -r requirements.txt`
7. Start:
   `py app.py`
8. Open `http://127.0.0.1:5000` in Chrome.

## Demo admin login
- Email: `admin@evfinder.local`
- Password: `Admin123!`

Change the demo admin password and `SECRET_KEY` before any public deployment. This project is an educational prototype, not a verified live charger network.

## Important data note
The initial stations are sample/demo records around Kanyakumari district. They are not confirmed operational chargers. Availability and pricing are illustrative. For real-world data, integrate a trusted charging-network API or verified operator data source.

## Suggested future enhancements
- Integrate an EV charging network API / Open Charge Map (check API terms and keys)
- Add saved/favourite stations and user trip history
- Add route planning using a routing provider
- Add operator-verified live connector availability
- Add station reviews and admin edit/delete functions
