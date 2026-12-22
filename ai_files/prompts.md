# Prompts that mattered, in order (IM244C final project, So Momma 1121765)

All AI steps were run by the AI assistant Grok Bot on 2026-12-13 (Asia/Tokyo) at So Momma's request. The labelling model was the Grok Bot decision model (choice / yes-no questions). Exact templates and labels are in config/. Raw answers are in raw_outputs/.

0. Request to the assistant (relayed from So Momma, 2026-12-13 21:39 JST): "これやっといて" for the IM244 final project. Provisional decisions: solo, topic = complaint classification of the 16,205 Assignment-1 reviews with a 100-review manual check; draft only, do not submit.

1. Taxonomy proposal (assistant read 60 random 1-2 star reviews, outputs/discovery_60.json, kept out of the counting sample) -> 9 labels (config/criteria_v1.json).

2. Prompt v1 (config/criteria_v1.json), per review:
   "This is a 1- or 2-star Amazon customer review of a subscription box, in `itemN` (title and text). Pick the ONE main reason the customer is unhappy. If the review names a specific problem (damage, missing items, billing) and also says 'not worth it', pick the specific problem."
   Pilot on 8 discovery reviews -> raw_outputs/pilot_v1_discovery8.json. Error seen: review 9777 ("Completely broken plant, and the other plant was dehydrated") labelled misleading_description.

3. Prompt v2 (config/criteria_v2.json): added priority rules (damage first; specific problem before value; other only if no reason). Pilot -> raw_outputs/pilot_v2_discovery8.json. 9777 fixed (damaged_or_dead). Review 13684 (order never arrived, customer service did not help) still value_for_money.

4. Prompt v3 = final (config/criteria_v3_final.json): added label customer_service and rule "(2b) If an order or box never arrived, choose missing_or_late". Pilot -> raw_outputs/pilot_v3_discovery8.json: 13684 STILL value_for_money (not fixed by prompting). 5165 changed from item_quality_or_selection (v2) to value_for_money (v3).
   Main run: 500 random 1-2 star reviews -> raw_outputs/main_v3_sample500.json.

5. Prompt v1 rerun on the 100 manual-check reviews, to compare prompt versions -> raw_outputs/check100_v1.json.

6. Second question ("asked again") for the 41 reviews where a keyword rule (damage / missing words) disagreed with the v3 label (raw_outputs/recheck_yesno.json):
   - damaged_or_dead: "Does the customer say that an item or the box ARRIVED broken, damaged, smashed, leaking, dead (plant/flowers) or expired? Items that broke later during use do not count."
   - missing_or_late: "Does the customer say that an item or a whole box was missing, not received, never delivered or skipped?"
   Yes (p >= 0.7) -> label replaced (scripts/02_analyze.py).

[要記入: So Momma, add any prompts/chats you use yourself (e.g. when writing your own parts), in order]
