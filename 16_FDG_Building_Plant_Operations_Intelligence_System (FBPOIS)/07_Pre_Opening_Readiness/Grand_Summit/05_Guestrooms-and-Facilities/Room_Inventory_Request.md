# Grand Summit — Room Inventory: request and format (REQ-004 / IG-002)

**To:** Project Management / Construction · **Closes:** gap IG-002 (total guestrooms and floors) and feeds IG-003 / MD-002 (Package A rooms)

Please send the approved room inventory as a spreadsheet or CSV with one row per guestroom, using the columns in [Room_Inventory_Template.csv](Room_Inventory_Template.csv):

| Column | Required | Example | Notes |
|---|---|---|---|
| `room_no` | yes | `0501` | As on the door sign. Unique across the hotel; if towers repeat numbers, prefix them (`T1-0501`). In Excel, format this column (and `connecting_to`) as **Text** before typing, or Excel drops the leading zero; the check warns when it finds room numbers stored as numbers |
| `floor` | yes | `L05` | As on the drawings |
| `room_type_code` | yes | `K` | Short code, 1–6 letters/digits; the same code always has the same name |
| `room_type_name` | recommended | `Deluxe King` | |
| `opening_package` | no | `A` | A, B, C or F once management decides MD-002; blank until then |
| `accessible` | no | `Yes` | Yes / No; blank if not yet known |
| `connecting_to` | no | `0502` | Room number of the connecting room, if any |
| `notes` | no | | |

Send the approved floor plans with it (REQ-003). The revision of the plans the list was taken from goes in the covering message.

## What happens when it arrives

```
python tools/pre-opening-readiness/por_tool.py rooms <package> <inventory.xlsx> --rows <folder>
python tools/pre-opening-readiness/por_tool.py app   <package> <app.html> --rooms <inventory.xlsx>
```

1. `rooms` checks the list and names the spreadsheet row of each problem. It catches:
   - duplicate rooms, and two rooms that would get the same ID;
   - bad codes, and a type code with two names;
   - connecting rooms that do not exist, or a room connecting to itself;
   - room numbers stored as numbers.

   It then prints what IG-002 asks for: total rooms, rooms per floor and per type, accessible rooms, and the split by opening package. Log the file as an SRC row and close IG-002 with that evidence. It reads .xlsx and CSV, including Excel's Windows CSV; an old .xls must be saved as .xlsx first.
2. `--rows` writes draft rows for the Construction and Turnover Register (`GS-AREA-<floor>-<room>`) and the Guestroom Acceptance Register (`GS-RM-<floor>-<room>`). Rooms already registered are skipped. Statuses start as *Not Provided* / *Not Started*: nothing is reported until the contractor reports it.
3. `app --rooms` builds the inspection app with the real rooms and no sample data. Phones that already hold work keep every inspection result.
   - Missing rooms are added.
   - Rooms move to the list's floor and room type.
   - The sample preview's invented "typical N/A" lines are dropped.
   - The same happens after any restore.

## Where to keep the list (MD-012)

This repository is public, and management has not yet decided whether project records may be stored here (MD-012 / IG-034). Until it does, keep the inventory **outside the repository** and pass it to the commands by path. If MD-012 allows it, save it as `Room_Inventory.csv` in this folder and the app build picks it up automatically.
