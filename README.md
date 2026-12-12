# River Room

A private No-Limit Texas Hold'em table for up to 8 friends, with optional video and voice at every seat. Play chips only, no real money.

It is a single static page (`index.html`). There is no server of our own: the host's browser runs the game, and players connect to each other peer to peer through [PeerJS](https://peerjs.com).

## How it works

- **Host is the dealer.** The host's tab holds the deck and game state and sends each player only what they are allowed to see. If the host tab closes, the game pauses until it reopens.
- **Joining.** Guests open the invite link and request a seat. The host admits them after checking the short code shown on both screens.
- **Video and voice.** One two-way call per pair of players. The player with the smaller peer id dials, and the call starts once either side turns on a mic or camera. Muting or toggling the camera swaps tracks in place, so nobody is redialled.

## Relay (TURN) servers

PeerJS ships a STUN server and a community TURN relay on port 3478. Friends on strict office or mobile networks may still fail to connect. To add a stronger relay, paste its entries into `ICE_SERVERS` near the top of the main script in `index.html`. Everything in this file is public, so only use credentials intended for browsers.

## Tests

```
node test/engine.test.js
```

Plays a few thousand random hands and fails if chips are ever created or lost, a hand gets stuck, or the engine rejects a legal move.

`test/media.e2e.py` is an end-to-end check of admission and the media calls using three headless Chromium contexts with fake cameras. It needs Playwright for Python, a local PeerJS server on port 9000 (`npm i peer peerjs`), and the page served at `http://127.0.0.1:8000/index.html`.
