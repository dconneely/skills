# Ticket outage on 14 June

The ticket page was down from 09:12 to 10:05. People who had already bought a ticket could still
show it at the gate. This was a fault in the card reader software, not an attack, as the local paper
reported.

## What happened

- 09:12 The the ticket page stops loading. Sales stop.
- 09:20 Bram restarts the web server. Nothing changes.
- 09:31 We suspect the network and ring the provider, who find nothing wrong.
- 09:48 Ilse sees that the card reader software had updated itself at 09:11.
- 09:55 Ilse puts the earlier version of the card reader software back.
- 10:05 The ticket page loads again.

## What we lost

The gate had three queues instead of one, for cash, cards and tickets already bought. We sold about
40 fewer tickets then usual for the hour.

## What we will do

Turn off automatic updates on the card reader before the next event. Bram will do this by 1 July.
