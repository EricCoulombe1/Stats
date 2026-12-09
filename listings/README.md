# Listing assets

Web-sized photos for Eric Coulombe's custom listing pages on ericcoulombe.com.
Each listing gets its own folder; the pages themselves live on myRealPage and load
these photos from https://stats.ericcoulombe.com/listings/<listing>/img/.
Fonts come from /assets/fonts (shared E&V brand fonts).

Don't rename or delete a listing's folder while its page is live (including the Sold stage).

`<listing>/page-block.html` is the source of the page's myRealPage Custom Code block (keep it in sync with what's live).

Investment-property pages (buyer-side, not Eric's listings): `10416-99-ave-fort-st-john/` and
`8420-88-ave-fort-st-john/` hold the photos and `page-block.html` source for
ericcoulombe.com/10416-99-ave-fort-st-john.html and /8420-88-ave-fort-st-john.html,
linked from Current Opportunities (investmentproperties.html). Their figures are fixed in the
block (computed with the shared EC engine, then independently re-checked); rebuild them if price,
rents or costs change. Current photos are low-resolution placeholders until the agent's originals arrive.
