# Audit findings

| Original issue | Consequence | Maintained correction |
|---|---|---|
| Hardcoded MongoDB credentials and course-specific port | Setup was tied to one environment; credentials were committed | Explicit environment settings and a credential-free synthetic demo |
| Imported module name differed from the uploaded filename | Notebook import could fail | Installable package and standalone entry point |
| Referenced logo and animal dataset absent | The snapshot could not reproduce the complete historical UI | Clearly labeled synthetic fixtures; no invented original data/logo |
| Deprecated PyMongo insert/update APIs | Current PyMongo could not use the intended CRUD operations | `insert_one`, validated ID-targeted update, explicit delete and current read APIs |
| Age conditions used `$lte` on the lower endpoint and `gte` without `$` | Intended profile queries could fail or match no valid age range | Explicit inclusive lower/upper bounds checked against real MongoDB |
| Cumulative click counts controlled branch priority | A prior filter could override a later choice or reset | One current-profile input |
| Breed strings were supplied as pie-chart values | Chart values were not valid animal counts | Category counts displayed as a bar chart |
| Map callback indexed row zero unconditionally | Empty results could crash; row selection was ignored | Stable-ID focus, empty handling and recorded-coordinate plot |
| Graph used only the current table viewport | Chart composition changed with pagination | Counts derived from all filtered rows |

Maintained filter bounds use the original endpoint values as the explicit revised protocol: water/mountain 26–156 weeks, tracking 20–300 weeks. They are not independently verified against a separate missing assignment rubric and are not a validated rescue-fitness model. The German Shepherd spelling is corrected. Original files remain byte-identical and private; credentials have not been removed from historical Git objects.
