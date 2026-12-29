# Household assistant: a new family member's well visits

How to put a baby's or a child's checkups into Health ([health-agent.md](health-agent.md)), so it says when each one
is due to book. Prepared 2026-12-29 for issue #294, so that only a name, a date and a provider are left to fill in.
Those go into files on the server, **never into this repo**.

**The pediatrician's own schedule wins.** The ages below are general guidance, and a doctor may ask for more visits.

## When the visits are

From the American Academy of Pediatrics' (AAP) page for parents,
[Well-Child Care: A Check-Up for Success](https://www.healthychildren.org/English/family-life/health-management/Pages/Well-Child-Care-A-Check-Up-for-Success.aspx)
(updated 2026-03-17, read 2026-12-29). The AAP's
[periodicity schedule](https://downloads.aap.org/aap/pdf/periodicity_schedule.pdf), written for doctors, lists the same
ages. The copy that could be read was its April 2023 edition. The AAP's
[page about it](https://www.aap.org/en/practice-management/care-delivery-approaches/periodicity-schedule/) describes a
2024 edition, whose listed changes are to footnotes, not to the ages.

| Visits | Ages | Due every |
|---|---|---|
| First week | 3 to 5 days, and within 48 to 72 hours of leaving the hospital | Book it before going home |
| First months | 1 and 2 months | month |
| | 4 and 6 months | 2 months |
| | 9, 12, 15 and 18 months | 3 months |
| | 2 years, 2½ years and 3 years | 6 months |
| After that | Every year from 4 to 21 | year |

The periodicity schedule also recommends a **visit before the birth** for first-time parents.

## Setting it up

One chore covers every visit. Its repeat changes four times as the gaps grow.

1. **Add one row to each file** in `~/household-data/` on the server, with your own words in place of the `<...>`:

   `chores.csv`. `last_done` is the **birth date**: Grocy then keeps every due date on that day of the month (the 28th at
   the latest).
   ```csv
   name,cadence,last_done,assignee,description
   Book: <name> well visit,monthly,<YYYY-MM-DD>,,
   ```
   `appointment_kinds.csv`. `match_words` are the words the calendar uses for these visits.
   ```csv
   person,kind,provider,how_to_book,notes,match_words
   <name>,well visit,<provider>,<phone or portal>,,"well visit, checkup, pediatrician"
   ```
2. **Import them** as in [health-agent.md](health-agent.md) → "Setting it up", step 2: a dry run, `--apply`, then
   `--apply` again, which must say `writes: 0`.
3. **Check it in the Health chat:** "What's due to book?" lists the 1-month visit when it is within 30 days, and "What's
   coming up?" lists it once it is in the calendar.

**After each visit**, tell Health it happened. Logging it sets the next due date.

**After these four, change the chore's period in Grocy too** (the import never changes a chore that is already there):

| After the visit at | Set the period to |
|---|---|
| 2 months | monthly, every 2 |
| 6 months | monthly, every 3 |
| 18 months | monthly, every 6 |
| 3 years | yearly, every 1 |

## What to watch for

- **A visit in the month before its due date** makes the next one due a month early, because Grocy counts from the month
  of the visit. Use Grocy's "Reschedule next execution" on the chore to put it right.
- **Calendar entries need the right words.** Health shows an event only when its title has one of the `match_words`.
- **Vaccines and medicines are not tracked here.** Health is for appointments and gives no medical advice.

**Checked 2026-12-29:** the row above, read by `grocy_import.py`, was run through Grocy's own due-date formula
(`migrations/0185.sql`) for births on the 8th and on the 30th, with visits on time and three days late. All 13 visits to
age 5 came due on the right date. It has not been tried on the live Grocy.
