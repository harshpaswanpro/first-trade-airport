# Tracking plan

| Event | When | Detail | Question it answers |
|---|---|---|---|
| `start` | The customer opens a negative balance | none | How many people have the problem? |
| `screen` | A screen opens | `home`, `funds`, `ledger`, `entry`, `why` | Where do they go? |
| `tap` | A button is pressed | where it leads | How much work is it? |
| `answer` | They say what the reason was (test only) | `right`, `wrong` | Did they understand? |

Every row also has `run`, `version` (`today` or `proposed`) and `ms` since the start.

**Privacy:** no name, account number or amount is recorded. The kiosk keeps events in the browser, and they leave it only if the visitor saves the file.

**Checks:** `gatecheck funnel` refuses unknown events, unknown screens and time that runs backwards.