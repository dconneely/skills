# Account activity report sharing

## Purpose

The account-management application lets a signed-in customer export a summary of their account
activity and hand it to someone else, such as a bookkeeper or a family member, without giving that
person an account of their own. This document describes how the feature is built. It is aimed at the
engineers implementing the feature and at the support staff who will operate it.

## Report contents

A report is a single document generated from the customer's account. It always contains:

- the customer's full name,
- the customer's postal address,
- the customer's complete order history, including every order number, item, quantity and amount.

No other categories of data are included, and nothing is anonymised or aggregated before it is put
into the report. The report is generated as a PDF and stored server-side alongside the link that
points at it.

## Generation flow

When a customer opens the "share my activity" page, the application first shows a summary of what
the report will contain: their full name, postal address and complete order history. The page states
plainly that anyone who has the link can open the report, and the customer must tick a checkbox and
press "Generate report" before the report is created. The report is not generated unless the
customer completes this step, so a customer always sees this statement before their data is copied
into a shareable document.

Once accepted, the report is generated synchronously from the customer's current account data, the
PDF is stored, and the customer is shown a link they can copy and send to the other person. The
customer can generate as many reports as they like, and each generation produces a new link. There
is no limit on how many reports a customer may create in a day.

## Share links

A share link has the form `https://account.example.invalid/reports/<id>`, where `<id>` is a numeric
identifier assigned by the report store. Reports are numbered from 1 upward, one at a time, so the
first report generated on the system is `1`, the next is `2`, and so on, with a single counter
shared across all customers.

A link works forever: once it has been created it continues to open the report, and there is no
setting to turn a link off, to shorten its lifetime, or to require a second factor before it opens.
The link is the only thing needed to view the report.

Opening a link does not require signing in, and the viewer does not need to prove who they are. The
viewer sees the report exactly as it was generated, with no watermark or other marker identifying
them.

## Storage and retention

Generated reports and their links are kept in the application's report store. There is no retention
period and no deletion path in the current design, so a report stays available until the store is
cleared by hand. Links are not removed when the customer closes their account, and there is no
customer-facing control to delete a report or revoke a link after it has been shared. If a customer
wants a report taken down, they must contact support and ask for it to be removed manually.

## Access logging

Every time a report link is opened, the application writes an access log entry. The entry records
the full report URL, including the numeric id, together with the viewer's IP address and the time of
the request. Access log entries are kept indefinitely and are not rotated or purged on a schedule.
Access logs are available to anyone with internal support access, which includes customer support
staff and the engineering team, and there is no additional approval step to read them.

## Data included in the report

The report is all-or-nothing. There is no option to limit the report to a date range, to a subset of
fields, or to a summary rather than the full order history.

## Out of scope

The first version of the feature does not include notifications, so the customer is not told when
someone opens their report, and there is no view for the customer to see which links they have
created or whether those links have been used. Support can see the access logs described above, but
the customer cannot.

## Error handling and operational notes

If generation fails, the customer is told to try again; no partial report is stored. Reports are
generated on demand rather than on a schedule, and the PDF is rendered from the account data as it
exists at the moment of generation. The report store is backed up as part of the application's
normal backup schedule, and access logs are treated as operational data for the support team.
