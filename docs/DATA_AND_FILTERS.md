# Data and filter contract

Required fields are `animal_id`, `name`, `animal_type`, `breed`, `sex_upon_outcome`, `age_upon_outcome_in_weeks`, `location_lat`, and `location_long`. Text must be nonblank and bounded; age must be a finite number from 0 to 2,000 weeks, latitude from -90 to 90 and longitude from -180 to 180. Unknown source fields are not exposed by the dashboard. Animal IDs must be unique. At most 10,000 matching records are displayed; larger sources fail explicitly rather than showing an undisclosed truncated result.

Age refers to the recorded outcome, not necessarily an animal's current age. Coordinates are recorded data, not current tracking. Synthetic fixtures use invented names and approximate fictional coordinates to exercise the UI; no real animal or location history is implied.

| Profile | Breeds | Recorded sex/status | Inclusive age range |
|---|---|---|---|
| Water | Labrador Retriever Mix, Chesapeake Bay Retriever, Newfoundland | Intact Female | 26–156 weeks |
| Mountain/wilderness | German Shepherd, Alaskan Malamute, Old English Sheepdog, Siberian Husky, Rottweiler | Intact Male | 26–156 weeks |
| Disaster/tracking | Doberman Pinscher, German Shepherd, Golden Retriever, Bloodhound, Rottweiler | Intact Male | 20–300 weeks |

All profiles except the unfiltered view require `animal_type` to be `Dog`. Matching is exact for the recorded categorical strings. These are transparent course-derived query rules, not machine-learning predictions or professional suitability assessments.

`MongoShelter.create(record)` validates required fields and inserts one record; duplicate IDs fail through MongoDB's unique index. `read(profile)` returns public validated fields. `update(animal_id, changes)` permits only known non-ID fields and returns the changed record or `None`. `delete(animal_id)` targets exactly one validated ID and returns whether a record was removed. Empty filterless destructive operations are not supported. The first write verifies a unique animal-ID index; an existing duplicate collection must be cleaned deliberately by its owner, not silently altered by this code.

The dashboard does not expose CRUD write endpoints or an administrative login. Use an appropriately scoped read-only database account for dashboard access. The repository API is a local library, not a concurrent transactional application or hosted service. Database roles, TLS, backup and deployment policy remain environment-specific.
