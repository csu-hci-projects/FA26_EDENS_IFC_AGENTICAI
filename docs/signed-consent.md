# Signed consent for the class study

Signed consent runs on the existing Render service and uses the existing
PostgreSQL database. It stores signed forms in `signed_consent.records`, a
separate schema with no foreign key to study tables. The app's researcher key
cannot open the signed forms. Database administrators with access to both
schemas can read both sets of records.

## Current form and existing consents

The [current consent form](consent/CS567-Class-Consent_RE.docx) incorporates
the accepted wording changes from the supplied Word document. The clean copy
and the app's consent page use the revision date November 18, 2026. The signed
online form records new submissions as `2026-11-18-signed-online`.

Previously completed consent forms remain valid. Do not ask those participants
to sign again, overwrite their stored form versions, or remove their study
responses because of this wording update. The earlier online version,
`2026-11-13-signed-online`, remains in existing records and exports. No database
migration or consent reset is needed.

For new recruitment, participants must be at least 18, currently enrolled at
CSU, and have completed or be currently enrolled in at least one security-focused
programming course. The revised form removes the separate introductory-familiarity
criterion and the eligibility of former CSU students. Apply these updated
criteria going forward; do not invalidate existing consents.

The background question now asks whether a participant has completed **or is
currently enrolled in** a security-focused programming course. Previously
collected `security_course` answers retain their original meaning (completed
coursework); do not reinterpret or recode them as answers to the revised question.

The signed online page uses the same study wording, with an explicit disclosure
that it collects a name, typed signature, date, and consent choice separately
from study responses. The Word copy retains the paper/verbal signature fields.

## Enable on the existing service

Confirm that the instructor accepts typed signatures and that the updated
consent wording fits the class procedure before collecting real names.

1. Deploy the updated project to the existing Render service. Keep the current
   start command, database connection, selected case materials, and
   `APP_MODE=study`.
2. Set `CONSENT_ADMIN_KEY` in that service's environment to a newly generated,
   random secret of at least 32 ASCII characters. Use a different value from
   `RESEARCH_ACCESS_KEY`. Save and deploy. The app creates the consent schema
   on startup. The configured PostgreSQL role needs permission to create the
   schema and table on first deployment.
3. Share the [study homepage](https://ifc-research-demo.onrender.com/) or the
   [signed consent page](https://ifc-research-demo.onrender.com/consent) in the
   class forum. The homepage's **Review consent form** button opens the signed
   form. Reviewers download the signed forms from
   [/consent/records](https://ifc-research-demo.onrender.com/consent/records)
   using username `consent` and the new consent key as the password. Store
   any downloads in restricted-access storage.

The form records the participant's name, typed signature, calendar date, form
version, and Yes or No decision. A No submission ends the consent flow. After
a successful Yes submission, everyone gets the same link to the study setup.
The link includes no receipt number, participant code, name, or session ID.
The study retains its separate consent acknowledgement and participant code.
A team member who obtains paper or verbal consent records their name on that
form. The setup URL itself does not verify a signed consent record.

The signed table stores no exact submission time. Limit access to hosting logs,
which can still contain request times. At the end of the consent retention
period, delete the signed records and any downloaded copies according to the
class procedure.
