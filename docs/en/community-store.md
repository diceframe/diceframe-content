# Open a community store

[简体中文](../zh/community-store.md)

A community store is useful when your group regularly shares adventures, character cards, or sourcebooks. To share one pack, send the `.dfplugin` for local import. To list it in the built-in catalog, follow the [registry submission process](plugin-registry.md).

| Mode | What it offers | What you need |
| --- | --- | --- |
| Static store | Listings, subscriptions, installs, and updates | GitHub Pages, Cloudflare Pages, or another static HTTPS host |
| Interactive store | Also offers likes, ratings, and favorites across devices | A public domain, a Docker Compose server, and a privacy notice |

Both modes use the [DiceFrame Bazaar](https://github.com/diceframe/diceframe-bazaar) template. Test read-only `.dfplugin` content packs you have permission to distribute. Packs with scripts, executable mechanics, or prebuilt interfaces require a different distribution channel.

## Option 1. Publish a static store on GitHub Pages

1. Open the [template](https://github.com/diceframe/diceframe-bazaar), then choose **Use this template → Create a new repository**. Create a public repository.
2. Set `name` in `bazaar.yml` and put your tested `.dfplugin` files directly in `packs/`. Keep one version per package ID.
3. Open **Settings → Pages → Build and deployment** and select **GitHub Actions** as the source. Go to **Actions → Build and deploy bazaar → Run workflow** and run it once on `main`. Subsequent pushes to `main` deploy automatically.
4. Copy the site URL from the deployment details and append `store.json`, for example `https://your-name.github.io/your-bazaar/store.json`. In DiceFrame, open **Content → Content Packs → Community stores** to preview and add the URL. You can practice with the [sample catalog](https://diceframe.github.io/diceframe-bazaar/store.json).

<details>
<summary>Use Cloudflare Pages or your own static host</summary>

From the template repository root, run these commands with Python 3.11 or newer:

```sh
python -m pip install -r requirements-build.txt
python -m tools.build_bazaar
```

Upload the contents of `dist/` to Cloudflare Pages with Direct Upload, or place them on a Nginx or Caddy site with the directory structure intact. Under a subdirectory named `club/`, the subscription URL would be `https://example.org/club/store.json`. Serve the catalog, archives, and images directly on the same public HTTPS origin. Use port 443, allow identity encoding, and keep files accessible without sign-in or redirects. Share the full `store.json` address.

</details>

## Option 2. Host an interactive store with Docker Compose

1. Clone the [template](https://github.com/diceframe/diceframe-bazaar) and prepare `packs/` and `bazaar.yml`. Point a public domain to your Docker Compose server and open ports 80 and 443.
2. Run the local build commands above to create `dist/`. Copy `.env.example` to `.env` and set `BAZAAR_DOMAIN`.
3. Copy `privacy.example.txt` to `privacy.txt` and fill in the operator, contact information, data collected, purposes, log and backup retention, and deletion process.
4. Start the services:

```sh
docker compose up -d --build
```

The template includes Caddy, which obtains and renews the HTTPS certificate and forwards request methods, paths, and Authorization headers. Keep the private SQLite volume when updating the service. Before sharing the address, check `/store.json`, `/privacy`, and `/api/v1/status` on the same origin.

Likes, ratings, and favorites are available by default. To offer only likes and ratings, append these four arguments to the `bazaar` service's `command` list, then run Compose again:

```yaml
      - --feature
      - likes
      - --feature
      - ratings
```

If you use an existing HTTPS reverse proxy, forward the methods, paths, bodies, and Authorization headers. Keep private responses out of caches and credentials and pairing codes out of logs. Operators manage their own rate limits, abuse reports, and private database backups.

## Publish, update, pause, or withdraw packs

- **Publish**. Add a pack to `packs/` and deploy again. Check your permission to distribute it and its minimum client version.
- **Update**. Keep the package ID and increase the numeric version, for example from `1.0.0` to `1.0.1`. Replacing archive bytes under the same version causes a conflict. For manual uploads, publish new archives and covers before replacing `store.json` at its existing address.
- **Pause or withdraw**. Set the pack's status to `paused` or `withdrawn` in `bazaar.yml`. Installs and updates are disabled for that entry. Installed copies and saves remain. On a static host, remove the public archive and relevant caches separately if you need to stop direct downloads.
- **Add a cover**. Declare `"cover": "assets/cover.webp"` at the top level of `plugin.json`. Use a single-frame PNG, JPEG, or WebP, up to 8 MiB, 8,192 pixels per edge, and 24 million pixels total. The builder creates a metadata-free JPEG thumbnail and its digest. The original image stays in the pack.
- **Update an interactive store**. Run `python -m tools.build_bazaar --output dist.next`. Stop the Compose services, move the old `dist` aside, rename `dist.next` to `dist`, and start Compose again. Keep the subscription URL and database volume stable.

```yaml
name: Pine Club
packages:
  pine-harbor:
    status: paused
    stats:
      downloads_total: 12
```

Use `python -m tools.build_bazaar --convert` to publish a read-only copy of a legacy auto-import pack while preserving the source. Check the converted pack before publishing.

## Subscribe and use interactions

- Choose **Add store** under **Community stores**, preview the `store.json` URL, and check the name, address, and entry count. Your DiceFrame host contacts the operator when you browse or interact. Subscribe only to addresses you trust.
- Select the store, check the ID and version, and install. To enable a new pack, use **My content packs**. Return to the original subscription to update.
- Review the privacy notice before creating an anonymous identity. Likes and ratings contribute to public totals. Favorites start as local bookmarks. When you enable **Sync favorites**, only subsequent changes sync.
- Generate a pairing code from a connected device and use it on a new device subscribed to the same store. The code is single-use and expires after ten minutes. A paired device can delete the whole identity, so keep pairing codes private.
- **Disconnect this device** revokes the current device. **Delete store identity** erases remote interactions and revokes all paired devices. Removing the subscription or forgetting the local identity clears the local connection while the operator retains remote records.

## Troubleshooting and protocol references

- If preview fails, check the HTTPS certificate, direct catalog URL, and response from the host running DiceFrame. If only the cover is missing, verify `covers/<sha256>.jpg`. You can clear local thumbnails in **Settings → About & Maintenance → Store cover cache**.
- For a source conflict, update from the original subscription. A package ID can be installed once. Adding the subscription again cannot repair update authority.
- To write your own publisher or service, see the [catalog protocol](https://github.com/diceframe/diceframe/blob/main/docs/plugins/COMMUNITY_STORE_V1.md) and [interaction API](https://github.com/diceframe/diceframe/blob/main/docs/plugins/STORE_INTERACTIONS_V1.md).
