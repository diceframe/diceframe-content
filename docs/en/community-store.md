# How to open a community store

[简体中文](../zh/community-store.md)

If your **Content Pack Market** has a **Community stores** button, you can share a collection of packs through one stable HTTPS address. You host the files and players choose whether to subscribe. To appear in the default store, follow the separate [registry submission process](plugin-registry.md).

> **Check your version first.** This guide applies to builds that include Community stores and `scripts/build_content_store.py`. If either is missing, you can share individual `.dfplugin` files for local import from Content Packs.

## Publish your first catalog

You need an HTTPS static file host and a checkout of the main DiceFrame repository with the Python dependencies installed as described in the [deployment guide](deploy.md). Python is only needed to build the catalog. The web server needs neither DiceFrame nor a database.

1. Create `my-packs` at the root of the main repository. Place the `.dfplugin` files you have permission to distribute directly inside it. Keep only one version per package ID and test each package on a separate instance.
2. Run this from the main repository root. Replace the store name. The output directory `store-site` must not already exist.

```sh
python -m scripts.build_content_store ./my-packs ./store-site --name "Pine Club"
```

3. Upload `store-site/store.json`, `store-site/packs/` and the optional `store-site/covers/` together, preserving their relative paths. If you publish the contents of `store-site` under `club/`, the subscription URL will look like `https://example.org/club/store.json`. Substitute your own domain.
4. Open the subscription URL while signed out. It should return JSON directly, and the listed package paths should download files. If the catalog includes a cover digest, check that the matching `covers/<sha256>.jpg` opens directly. Share the **full store.json URL** with players. Repository pages, file previews and home pages cannot be used as catalogs.

Only static, read-only content packs are supported. Process entry points, executable mechanics and prebuilt interfaces are blocked. For an older auto-import pack you created, append `--convert` to make a separate read-only copy. The input stays untouched. Check how players select characters, lorebooks and worlds after conversion. Enabling a read-only pack does not automatically import all its content into the user library.

## Add cover art

Set `"cover": "assets/cover.webp"` at the top level of the pack's `plugin.json`. Place the original image at that path in the pack. Use a single-frame WebP, PNG, JPG or JPEG whose format matches its extension. The source limit is 8 MiB, with a longest edge of 8,192 pixels and at most 24 million pixels overall. Cards display a centered 16:9 crop, so prepare the art at that ratio and keep the subject near the center.

The builder strips thumbnail metadata and scales the image to fit within 640 × 360 pixels. It saves a JPEG of at most 256 KiB. The catalog field `cover_sha256` identifies the exact bytes at `covers/<sha256>.jpg`. The pack still distributes its original image, so check that image for private information before publishing. Missing, invalid or unavailable covers show default artwork and the pack stays usable. To add covers to an existing store, rebuild the catalog and upload its `covers/` folder. The manifest must reference an image inside the pack.

Serve the catalog and covers from the same HTTPS origin, with `covers/` beside `store.json`. The DiceFrame host retrieves and verifies thumbnails. The player's browser only calls its own DiceFrame instance, so the store needs no CORS configuration for covers. Serve the public files directly without sign-in, browser cookies, Referer checks or redirects.

## Test a subscription

1. As the instance administrator, open **Content → Content Pack Market** and choose **Community stores** to switch the market view. Opening it only reads locally saved subscriptions. Choose a saved store to browse it, or paste a new catalog URL and select **Preview store**.
2. Verify the URL, store name and item count before adding it. Names are supplied by operators. Use the URL to identify the source.
3. Choose the store, search for a pack, check its ID and version, and install it. New installations start disabled. Open the pack under **Installed Packs** to enable it.
4. By default, the bookmark button saves a favorite in this browser. Select **Bookmarks only** in the same store to see it. Switching browsers, clearing site data or removing and adding a subscription again can make those bookmarks unavailable.

Subscriptions belong to the instance. Joining a game does not subscribe other players. Store content and statistics are supplied by the independent operator without official review. When you preview, browse or install, the DiceFrame host connects directly to the store. Its operator can see the connection source. Only add addresses you trust.

## Clear the store cover cache

Open **Settings → About & Maintenance** and look below **Runtime logs** for **Store cover cache**. Instance administrators can check the file count and disk usage, or select **Clear cover cache** and confirm. The built-in and community stores share a cache of up to 64 MiB and 512 thumbnails.

Clearing removes cached store thumbnails from this host. It keeps installed packs, original artwork, saves, subscriptions, bookmarks, online identities and logs. Thumbnails download again on demand when you browse.

## Updates and withdrawals

- **Update a pack.** Keep the package ID and increase its numeric version, for example from `1.0.0` to `1.0.1`. Replace the old input package and build into a fresh output directory. Upload the new files in `packs/` and `covers/` first, then replace `store.json` at its original address. Refresh the original store and update manually.
- **Pause or withdraw a pack.** Set its `status` to `paused` or `withdrawn`, or remove the entry. Existing installations and saves remain intact. To stop direct downloads as well, remove the hosted file and purge any cached copies.
- **Review every publication.** The builder marks each input pack as `active`. Exclude withdrawn files and reapply any pauses and statistics before publishing. The builder collects no analytics. Downloads, likes and ratings appear only when provided.

## Optional online interactions

Static stores can keep their current hosting. For likes, ratings and bookmark sync, use a source checkout that includes `scripts/serve_content_store.py`. Prepare `store-site`, a separate `private` directory and your UTF-8 plain-text notice in `privacy.txt`.

```sh
python -m scripts.serve_content_store --directory ./store-site --database ./private/store.sqlite3 --privacy-file ./privacy.txt --host 127.0.0.1 --port 8765
```

1. Reverse proxy a dedicated public HTTPS domain to this process. Preserve paths, methods, JSON bodies and the Authorization header. Disable caching of interaction responses and omit credentials and pairing codes from logs. For subdirectory hosting, strip the same prefix from all routes. Expose only the service routes. Keep source files, private data, the database and backups outside the public root.
2. Use the service for `/store.json`, files under `/packs/` and `/covers/`, `/privacy` and `/api/v1/`. It adds the interaction declaration to the catalog response. Serving a static catalog over it would hide this declaration. All features are on by default. Append `--feature likes --feature ratings` to offer only likes and ratings.
3. Check the catalog and privacy notice in a browser. Identify the operator, contact details, collected fields, purposes, log and backup retention, deletion and appeal procedures. Back up SQLite privately and account for revoked credentials when restoring. Set rate limits at the proxy. Operators handle vote abuse. Anonymous identities do not measure unique people.
4. Test two independent DiceFrame instances. Browsing should create no identity. Check changing and withdrawing a rating. If the interaction API goes offline, the catalog remains usable while its files remain available. To stop the entire process, provide static hosting at the original URLs first.

### Using interactions

- Select the store, open **Enable interactions**, and read the privacy policy. Choose **Create anonymous identity** on first use. Each subscription on a DiceFrame instance has a separate identity. Administrators of the same backend share it.
- Select the heart to like or unlike. Pick a star to rate, another to change, or the selected star again to withdraw. Operators still supply download counts from hosting logs. Clients do not report installations.
- Enable **Sync bookmarks** under **Interaction settings** on each instance. Local bookmarks stay private. Refresh for changes made elsewhere. After a conflict, check the refreshed list before retrying. Disabling sync restores the local view and keeps the store’s copy.
- Before changing devices, generate a pairing code on the connected instance. Subscribe to the same store on the new instance and enter the code before creating an identity. Each code works once for ten minutes. Keep it private. Paired devices can delete the entire identity.
- **Disconnect this device** revokes this instance’s session. Disconnecting the last device may leave the identity inaccessible. **Delete store identity** erases interactions and disconnects all paired devices. Removing a subscription only forgets the local link. Delete the identity first to erase remote data, or contact the operator if the service is unavailable. If the service has moved or is offline, **Forget locally** in interaction settings keeps your subscription and update access. The store keeps its records and authorization until revoked.

Developers can consult the [interaction protocol](https://github.com/diceframe/diceframe/blob/main/docs/plugins/STORE_INTERACTIONS_V1.md).

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| A browser can open the URL but preview fails | Test from the machine or container running DiceFrame. Use a public domain on standard HTTPS with a direct URL ending in `.json`. Remove sign-in, redirects and query parameters. Allow uncompressed responses. |
| Source or version conflict | Only one installation can occupy a package ID. Update from the original store. A newer version elsewhere cannot take over. Removing and adding a store creates a new subscription identity, so avoid doing this to repair updates. |
| File changed or verification failed | Rebuild and ensure the host serves the exact archive bytes produced by that build. Do not edit the hash to bypass a mismatch. |
| A card only shows default artwork | Check the manifest's image path and the generated `cover_sha256`. Publish the matching `covers/<sha256>.jpg` beside the catalog. Make sure the machine running DiceFrame can retrieve it from the same origin, then refresh the store. |
| A save blocks the update | Keep the old version and check affected saves in the pack details. Avoid deleting files or installation receipts by hand. |

Tool authors can consult the [static catalog format](https://github.com/diceframe/diceframe/blob/main/docs/plugins/COMMUNITY_STORE_V1.md).
