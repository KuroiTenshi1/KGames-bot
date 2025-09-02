# King's Game Bot

A bot for the King's Game, a game played in the anime "Ousama Game" (King's Game).

## Features
- Start a King's Game
- Assign roles to players
- Handle player actions
- End the game
- Display game status

## Requirements
- docker
- docker-compose

## Installation
1. Clone the repository:
   ```bash
   git clone
   ```
2. Navigate to the project directory:
   ```bash
    cd kings-game-bot
    ```
3. Build and run the Docker containers:
   ```bash
   docker-compose up --build
   ```
4. Access the bot in your Discord server.
5. Invite the bot using the generated invite link.
6. Configure the bot with the required permissions.

## Commands

- `/ping`: Responds with Pong!
- `/hello`: Greets the user
- `/inscription`: Inscription to Kings Game
  - `member`: user renaming
  - `restriction`: restriction of the game for the user like "don't want show my face on camera", to avoid any misunderstanding and to make the game more comfortable
- `/members`: List all members who have registered for the game
- `/newGame`: Start a new King's Game
  - `host`: user who will host the game
  - `players`: list of players to include in the game
    after the game starts, the bot will assign roles to players