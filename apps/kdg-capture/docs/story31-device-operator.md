# KDG Story 3.1 device checks

Use the active synthetic target and accounts in the current [KDG handoff](next-session.md).
The ready receipt gives the exact HTTPS address, certificate fingerprint, build
hashes and UTC expiry. The operator input gives the temporary identities and local
mail inbox. Use synthetic observations throughout.

1. Connect the phone to the test workstation's Wi-Fi. Install only the matching
   temporary KDG trust certificate from the ready receipt. On iPhone, install the
   profile and enable full trust for **KDG Synthetic Device Test** under
   Settings → General → About → Certificate Trust Settings. On Android, use the
   CA certificate option in the device security settings. Open the exact HTTPS
   address and confirm the browser shows no certificate warning. [Apple certificate trust](https://support.apple.com/en-ie/102390) ·
   [Android certificate settings](https://support.google.com/pixelphone/answer/2844832?hl=en).
2. In Android Chrome and iPhone Safari, add KDG to the home screen. Open it from
   its icon, record the device, OS/browser version and display mode, and sign in
   with a synthetic own account. Retrieve the emailed code from the operator's
   local Mailpit inbox. Wait for **Offline setup complete** before disconnecting.
3. Turn off Wi-Fi and mobile data. Open a new observation and explicitly save it.
   Quit and reopen the installed app offline. Verify the same saved observation
   opens, with Pending status. Reconnect, sync, and verify the same item appears
   as Synced. As the synthetic administrator, open the current online history and
   audit and confirm the item and original capturer appear.
4. On the installed devices, check the rating group, Ja/Nee, expanded details and
   save/sync announcements with TalkBack and VoiceOver. On a full desktop browser,
   test browser zoom with its actual zoom control and record the percentage and any
   control or content loss. Record device text size settings separately.

Run the remaining update, sign-out, account isolation and controlled interruption
cases against the existing [physical device protocol](testing.md#physical-device-protocol--execute-only-after-planning-approval).
For each run record the check, pass or failure, build identity, view or mode, and a
safe operation ID where available. Note a connection or certificate failure before
trying sign-in. Remove the temporary trust profile or CA certificate after the window.
