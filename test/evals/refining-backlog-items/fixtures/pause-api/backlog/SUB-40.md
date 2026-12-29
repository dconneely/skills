# SUB-40: Pause and resume subscriptions through the partner API

Type: feature. Status: open.

Partners' billing systems call our API; there is no screen for this. Today a partner has to cancel a
subscription and create a new one when a customer wants a break, which loses the customer's history.

## Requirements

1. An authorised partner can pause an active subscription. No charge is taken while it is paused.
2. The partner can resume a paused subscription. The next charge date moves later by the number of
   whole days it was paused.
3. Partners retry when a request times out, so the same pause or resume request can arrive twice.
   The second one changes nothing and gets the same result as the first.
4. Every accepted pause and resume is recorded with the partner, the time and the reason given. If
   the record cannot be written, the change is not made.
5. A partner can retrieve the pauses and resumes of a subscription, newest first.
6. A partner can see and change only its own customers' subscriptions. A request for another
   partner's subscription gets the same answer as one for a subscription that does not exist.
7. A paused subscription can be cancelled. A cancelled subscription cannot be resumed.

## Comments

**Finance:** We want a limit on how long a pause can last.

**Product owner:** Fair, but we have not settled the limit or what happens when it is reached.

**Developer:** Subscriptions, partner sign-in and cancelling already exist. Nothing records changes
to a subscription yet.
