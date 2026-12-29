# DEL-12: Let customers change the delivery address after ordering

Type: epic. Status: open.

## Description

Customers who notice a wrong address after ordering have to phone support, who cancel the order and
enter it again. We want customers to correct the address themselves from the order page.

Agreed with operations and the privacy team:

1. A signed-in customer can change the delivery address of their own order until the parcel is
   dispatched. After that, the order page says that the address can no longer be changed and shows
   the carrier's contact details.
2. The new address is checked against the same delivery-area rules as at checkout. An address we do
   not deliver to is refused, and the order keeps its old address.
3. If the new address is in a different delivery zone, the delivery charge is recalculated. A
   customer who owes more pays the difference before the change takes effect, a customer who owes
   less is refunded, and the depot's pick list for the order is reprinted, because picks are grouped
   by zone.
4. The customer gets an email confirming the change. It names the order but contains neither the old
   nor the new postal address.
5. Support staff can see that an address was changed, when, and by whom.

Out of scope: changing the delivery date, and orders sent in several parcels.

## Comments

**Operations lead:** The carrier collects at 16:00. Could we stop changes at 15:00 on the day of
dispatch?

**Product owner:** I need to talk to the carrier first. Not decided.

**Developer:** The new address-lookup provider has autocomplete. We could use it here.

**Support lead:** Some customers will still phone. Can support make the change for them?

**Product owner:** Yes, agreed. Same rules as for the customer. Please include it in this epic.
