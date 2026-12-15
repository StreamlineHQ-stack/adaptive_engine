import json
import re
from typing import Any, Dict, Optional
import requests
from currency_utils import format_usd_price, get_usd_rates

OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"


def _seed_priors_into_blocks(blocks: Dict[str, Any], niche_priors: Dict[str, Any]) -> Dict[str, Any]:
    """Injects cross-client Niche Repository alpha/beta priors into every new page block on Day 1."""
    arch_map = niche_priors.get("archetypes", {})
    for slot in ("hero", "proof", "cta"):
        for item in blocks.get(slot, []):
            arch = item.get("archetype")
            prior = arch_map.get(slot, {}).get(arch, {"alpha": 10.0, "beta": 40.0})
            item["alpha"] = float(prior["alpha"])
            item["beta"] = float(prior["beta"])
    return blocks


def generate_template_experience_graph(
    page_id: str,
    brand_name: str,
    niche_path: str,
    offer_summary: str,
    price_label: str,
    allow_discount: bool,
    niche_priors: Dict[str, Any],
    currency: str = "USD",
    fx_rates: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """Instant zero-cost Primed Reasoning compiler seeded with live Niche Repository priors."""
    active_rates = fx_rates or get_usd_rates()
    skit_price_str = format_usd_price(24.0, currency, active_rates, show_usd_ref=False)

    if niche_path == "creator.entertainment":
        blocks = {
            "hero": [
                {
                    "id": "h_vibe_match",
                    "archetype": "reel_vibe_match",
                    "intent_tags": ["reel_hook", "general"],
                    "headline": f"{brand_name} Official Drop: Get the Exact Hoodie, Sneakers & Catchphrase Merch From Today's Reel",
                    "subhead": f"{offer_summary} — tap below for instant checkout or custom fan shoutouts.",
                },
                {
                    "id": "h_fan_gig",
                    "archetype": "fan_shoutout_gig",
                    "intent_tags": ["dm_link"],
                    "headline": f"Want {brand_name} to Film a Custom Birthday Roast, Dance Duet, or Hype Reel?",
                    "subhead": f"Personalized 15-sec video delivered to your WhatsApp in 48 hours ({price_label}).",
                },
                {
                    "id": "h_brand_skit",
                    "archetype": "local_skit_sponsor",
                    "intent_tags": ["brand_sponsor", "offer"],
                    "headline": f"Brand & Cafe Collab Mode: Viral 18-Sec Skit + Geo-Tag Campaign by {brand_name}",
                    "subhead": "Turn local views into real footfall — proven skit hooks + escrow-protected delivery.",
                },
            ],
            "micro_elicit": {
                "question": "Hey! What brought you here from the Reel?",
                "options": [
                    {
                        "label": "Order a custom fan roast / shoutout",
                        "boost_proof_id": "p_viral_fans",
                        "boost_cta_id": "cta_fan_gig",
                    },
                    {
                        "label": "Sponsor a local brand / cafe skit",
                        "boost_proof_id": "p_local_roi",
                        "boost_cta_id": "cta_sponsor_skit",
                    },
                ],
            },
            "proof": [
                {
                    "id": "p_viral_fans",
                    "archetype": "viral_clip_social",
                    "audience": "fan",
                    "quote": "“420K+ organic Reel views this month & 180+ birthday shoutouts delivered with 5.0★ fan reactions!”",
                },
                {
                    "id": "p_local_roi",
                    "archetype": "local_cafe_case",
                    "audience": "sponsor",
                    "quote": "“Verified Sponsor ROI: 18-sec comedy skit drove 210+ weekend walk-ins for a local cafe in 72 hours.”",
                },
            ],
            "cta": [
                {
                    "id": "cta_fan_gig",
                    "archetype": "micro_gig_upi",
                    "friction": "low",
                    "audience": "fan",
                    "label": f"Order Custom Fan Shoutout / Duet ({price_label}) · Instant Checkout",
                },
                {
                    "id": "cta_sponsor_skit",
                    "archetype": "book_local_skit",
                    "friction": "high",
                    "audience": "sponsor",
                    "label": f"Book Local Brand Skit-in-a-Box ({skit_price_str} · Escrow Protected)",
                },
            ],
        }
    elif niche_path == "creator.educator":
        blocks = {
            "hero": [
                {
                    "id": "h_tutorial",
                    "archetype": "tutorial_vault",
                    "intent_tags": ["reel_hook", "dm_link"],
                    "headline": f"{brand_name}'s Complete Workflow & Template Vault From Today's Tutorial",
                    "subhead": f"{offer_summary} — plug-and-play system ready in 5 minutes ({price_label}).",
                },
                {
                    "id": "h_gear",
                    "archetype": "gear_stack",
                    "intent_tags": ["general"],
                    "headline": f"Every Tool, App & Studio Gear Piece {brand_name} Actually Uses Daily",
                    "subhead": "No sponsored fluff — tested setups with direct links & starter presets.",
                },
                {
                    "id": "h_media_kit",
                    "archetype": "brand_media_kit",
                    "intent_tags": ["brand_sponsor", "offer"],
                    "headline": f"{brand_name} Live Verified Brand Media Kit & High-Intent Funnel Slots",
                    "subhead": "Audited click-to-checkout conversion data — book a performance-backed Reel integration.",
                },
            ],
            "micro_elicit": {
                "question": "Welcome! Are you visiting as a follower or a brand partner?",
                "options": [
                    {
                        "label": "Follower — grab templates & presets",
                        "boost_proof_id": "p_follower",
                        "boost_cta_id": "cta_template",
                    },
                    {
                        "label": "Brand — view conversion media kit",
                        "boost_proof_id": "p_sponsor_roi",
                        "boost_cta_id": "cta_sponsor",
                    },
                ],
            },
            "proof": [
                {
                    "id": "p_follower",
                    "archetype": "follower_win",
                    "audience": "fan",
                    "quote": "“Used this exact Notion + prompt workflow and cut my weekly content prep from 6 hours to 45 mins!” — Dev K.",
                },
                {
                    "id": "p_sponsor_roi",
                    "archetype": "verified_roi",
                    "audience": "sponsor",
                    "quote": "“Verified Media Kit: 6.8% bio-link CTR, 41% save rate, and 3.4x ROAS across last 4 brand integrations.”",
                },
            ],
            "cta": [
                {
                    "id": "cta_template",
                    "archetype": "instant_template",
                    "friction": "low",
                    "audience": "fan",
                    "label": f"Download Creator Vault ({price_label}) · Instant Access",
                },
                {
                    "id": "cta_sponsor",
                    "archetype": "book_sponsor_slot",
                    "friction": "high",
                    "audience": "sponsor",
                    "label": "Reserve Integrated Reel + Smart-Bio Campaign Slot",
                },
            ],
        }
    elif niche_path == "ig_seller.skincare":
        blocks = {
            "hero": [
                {
                    "id": "h_ingredient",
                    "archetype": "ingredient_truth",
                    "intent_tags": ["reel_hook"],
                    "headline": f"{brand_name}: Clinical Barrier Repair Without Harsh Steroids or Fragrance",
                    "subhead": f"{offer_summary} — formulated for humid weather and sensitive skin.",
                },
                {
                    "id": "h_bundle",
                    "archetype": "routine_bundle",
                    "intent_tags": ["dm_link"],
                    "headline": f"The 3-Minute Evening Reset That Clears Stubborn Breakouts in 21 Days",
                    "subhead": f"Everything you need in one curated kit ({price_label}) — zero guesswork.",
                },
                {
                    "id": "h_viral",
                    "archetype": "social_viral",
                    "intent_tags": ["general", "offer"],
                    "headline": f"Why 4,800+ Instagram Shoppers Switched Their Daily Cleanser to {brand_name}",
                    "subhead": f"{offer_summary} — dermatologist-tested & cruelty-free.",
                },
            ],
            "micro_elicit": {
                "question": "Quick match — what is your #1 skin priority right now?",
                "options": [
                    {
                        "label": "Active acne & dark spots",
                        "boost_proof_id": "p_ugc",
                        "boost_cta_id": "cta_bundle",
                    },
                    {
                        "label": "Sensitive / damaged barrier",
                        "boost_proof_id": "p_dermat",
                        "boost_cta_id": "cta_quiz",
                    },
                ],
            },
            "proof": [
                {
                    "id": "p_ugc",
                    "archetype": "texture_ugc",
                    "quote": "“My forehead congestion calmed down in 11 days without peeling. Already on my second bottle!” — Riya M., Verified IG Buyer",
                },
                {
                    "id": "p_dermat",
                    "archetype": "dermat_badge",
                    "quote": "“pH-balanced (5.2), non-comedogenic, and patch-tested on 120+ sensitive skin volunteers.” — Clinical Lab Report",
                },
            ],
            "cta": [
                {
                    "id": "cta_bundle",
                    "archetype": "bundle_cod",
                    "friction": "high",
                    "label": f"Order Complete Kit ({price_label}) · Free Shipping + COD",
                },
                {
                    "id": "cta_quiz",
                    "archetype": "skin_quiz_offer",
                    "friction": "low",
                    "label": "Get Free 60-Sec Skin Routine Match + Sample",
                },
            ],
        }
    elif niche_path == "local.salon":
        blocks = {
            "hero": [
                {
                    "id": "h_first_visit",
                    "archetype": "first_visit_pkg",
                    "intent_tags": ["offer"],
                    "headline": f"{brand_name}: Signature Glow Facial + Scalp Analysis ({price_label})",
                    "subhead": f"{offer_summary} — zero waiting, private suite experience.",
                },
                {
                    "id": "h_local_trust",
                    "archetype": "transformation_local",
                    "intent_tags": ["dm_link", "reel_hook"],
                    "headline": f"Trusted by 900+ Local Clients for Event-Ready Hair & Skin",
                    "subhead": f"{offer_summary} — rated 4.9★ across verified neighborhood bookings.",
                },
                {
                    "id": "h_express",
                    "archetype": "express_slot",
                    "intent_tags": ["general"],
                    "headline": f"Need a Last-Minute Refresh Today? Express Slots Open at {brand_name}",
                    "subhead": "Book in 15 seconds on WhatsApp — pay at the studio after your session.",
                },
            ],
            "micro_elicit": {
                "question": "What are you booking for?",
                "options": [
                    {
                        "label": "Event / Bridal Transformation",
                        "boost_proof_id": "p_lookbook",
                        "boost_cta_id": "cta_whatsapp",
                    },
                    {
                        "label": "First-Time Skin / Hair Session",
                        "boost_proof_id": "p_google",
                        "boost_cta_id": "cta_voucher",
                    },
                ],
            },
            "proof": [
                {
                    "id": "p_google",
                    "archetype": "google_rating",
                    "quote": "“4.9★ from 340+ Google reviews — spotless hygiene, zero hard upsells, and punctual slots.” — Ananya S.",
                },
                {
                    "id": "p_lookbook",
                    "archetype": "bridal_reel_proof",
                    "quote": "“Booked my pre-wedding skin prep here and my makeup sat like glass for 14 hours.” — Meera K.",
                },
            ],
            "cta": [
                {
                    "id": "cta_whatsapp",
                    "archetype": "whatsapp_slot",
                    "friction": "low",
                    "label": "Hold Today's Slot on WhatsApp (Pay at Studio)",
                },
                {
                    "id": "cta_voucher",
                    "archetype": "deposit_offer",
                    "friction": "high",
                    "label": f"Lock First-Visit Package ({price_label})",
                },
            ],
        }
    else:
        # Default: coach.fitness
        blocks = {
            "hero": [
                {
                    "id": "h_mistake",
                    "archetype": "mistake_hook",
                    "intent_tags": ["reel_hook"],
                    "headline": f"{brand_name}: Why 45-Minute Cardio Sessions Stall Fat Loss After 30",
                    "subhead": f"{offer_summary} — built for busy professionals without crash dieting.",
                },
                {
                    "id": "h_timeline",
                    "archetype": "timeline_hook",
                    "intent_tags": ["dm_link", "offer"],
                    "headline": f"Drop 5–7 kg & Rebuild Strength in 90 Days With 3x30-Min Workouts",
                    "subhead": f"{offer_summary} — custom nutrition around your home food.",
                },
                {
                    "id": "h_identity",
                    "archetype": "identity_hook",
                    "intent_tags": ["general"],
                    "headline": f"1-on-1 Accountability Coaching Designed Around a 10-Hour Workday",
                    "subhead": f"Join 160+ clients coached by {brand_name} ({price_label}).",
                },
            ],
            "micro_elicit": {
                "question": "What is your #1 goal right now?",
                "options": [
                    {
                        "label": "Lose stubborn fat & boost energy",
                        "boost_proof_id": "p_dm",
                        "boost_cta_id": "cta_audit",
                    },
                    {
                        "label": "Build lean muscle & strength",
                        "boost_proof_id": "p_metric",
                        "boost_cta_id": "cta_direct",
                    },
                ],
            },
            "proof": [
                {
                    "id": "p_metric",
                    "archetype": "metric_case",
                    "quote": "“Lost 6.4 kg and 4 inches off my waist in 11 weeks while traveling twice a month for work.” — Rohan V., 34",
                },
                {
                    "id": "p_dm",
                    "archetype": "dm_screenshot",
                    "quote": "“First coach who adjusted my plan around Indian home meals instead of giving a generic PDF!” — Priya N., Verified Client DM",
                },
            ],
            "cta": [
                {
                    "id": "cta_audit",
                    "archetype": "low_friction_audit",
                    "friction": "low",
                    "label": "Claim Free 10-Min Body & Routine Audit",
                },
                {
                    "id": "cta_direct",
                    "archetype": "direct_checkout",
                    "friction": "high",
                    "label": f"Apply for 90-Day Coaching ({price_label})",
                },
            ],
        }

    seeded_blocks = _seed_priors_into_blocks(blocks, niche_priors)
    return {
        "page_id": page_id,
        "brand_name": brand_name,
        "niche_path": niche_path,
        "offer_summary": offer_summary,
        "price_label": price_label,
        "guardrails": {
            "allow_discount_banner": allow_discount,
            "approved_reassurance_copy": (
                "Special Session Perk: Priority Onboarding + Free Bonus Included"
                if allow_discount
                else "100% Escrow & Transparency Protection · Zero Hidden Fees"
            ),
        },
        "stats": {"impressions": 0, "conversions": 0},
        "blocks": seeded_blocks,
    }


def generate_llm_experience_graph(
    api_key: str,
    model_id: str,
    page_id: str,
    brand_name: str,
    niche_path: str,
    offer_summary: str,
    price_label: str,
    allow_discount: bool,
    niche_priors: Dict[str, Any],
    currency: str = "USD",
    fx_rates: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    base = generate_template_experience_graph(
        page_id, brand_name, niche_path, offer_summary, price_label, allow_discount, niche_priors,
        currency=currency, fx_rates=fx_rates,
    )
    if not api_key.strip():
        return base

    archetypes_desc = json.dumps(niche_priors.get("archetypes", {}), indent=2)
    prompt = f"""You are the Apexmorph Primed Reasoning Engine. Generate a high-converting adaptive landing page JSON blocks object for:
Brand/Creator: {brand_name}
Niche: {niche_path}
Offer: {offer_summary}
Price: {price_label} (Display Currency: {currency})

Keep the EXACT same JSON keys, IDs, archetypes, intent_tags, audience tags, and friction values as this template:
{json.dumps(base['blocks'], indent=2)}

Niche Archetype Win Priors:
{archetypes_desc}

Return ONLY valid JSON for the 'blocks' object (no markdown fences, no commentary)."""

    try:
        resp = requests.post(
            OPENROUTER_CHAT_URL,
            headers={
                "Authorization": f"Bearer {api_key.strip()}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://adaptive-studio.streamlit.app",
                "X-Title": "Apexmorph Adaptive Studio",
            },
            json={
                "model": model_id.strip(),
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.4,
            },
            timeout=40,
        )
        if resp.status_code == 200:
            raw = resp.json()["choices"][0]["message"]["content"] or ""
            cleaned = re.sub(r"^```json\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
            parsed_blocks = json.loads(cleaned)
            base["blocks"] = _seed_priors_into_blocks(parsed_blocks, niche_priors)
    except Exception:
        pass

    return base