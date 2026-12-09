# tvsiir-config

Signed over-the-air configuration for the **Ahmad net / TvSiir** Android app.

The app fetches `config.json` on start-up and on every refresh. It verifies the ECDSA
(P-256, SHA-256) signature with a public key baked into the APK, then applies the rules.
A bad/unsigned file is ignored and the last good copy or built-in defaults are used.

## Update workflow

1. Edit `src/config.json` (player tuning, selectors, server suffix list, announcement, …).
2. Sign it:
   ```bash
   python tools/publish.py
   ```
   The private key stays at `C:/Users/Ahmad/tools/tvsiir-config/private.pem` and is **not**
   in this repository.
3. Commit and push:
   ```bash
   git add src/config.json config.json
   git commit -m "config: <what changed>"
   git push
   ```

The app picks the change up on the next launch / refresh (raw GitHub first, then Pages,
then jsDelivr).

## Files

- `src/config.json` — human-editable payload.
- `config.json` — signed envelope served to the app (`payload` + `sig`).
- `tools/publish.py` — signs the payload.

## Notes

- Every field is optional; omitted values fall back to the built-in defaults.
- The app clamps unsafe values (buffer sizes, timeouts, server index, retries).
- The signature prevents a compromised mirror from changing player rules.
- `player.resolverScript` is an optional signed JS hook run once per page in the hidden WebView
  (before the generic probe). It can set `window.__playerSrc`, add `data-path` attributes, or
  click tabs. This is the last-resort OTA hook for site changes that selectors cannot express.
