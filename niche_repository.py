import json
import os
import random
from datetime import datetime
from typing import Dict, List, Any, Tuple

REPO_FILE = "niche_repo_state.json"

DEFAULT_NICHE_PRIORS: Dict[str, Dict[str, Any]] = {
    "coach.fitness": {
        "display_name": "Coaches & Consultants (Fitness / Transformation)",
        "total_impressions": 420,
        "total_conversions": 58,
        "archetypes": {
            "hero": {
                "mistake_hook": {"alpha": 24.0, "beta": 68.0, "desc": "Calls out the #1 mistake stalling client progress"},
                "timeline_hook": {"alpha": 31.0, "beta": 61.0, "desc": "Specific realistic timeframe without extreme restrictions"},
                "identity_hook": {"alpha": 15.0, "beta": 75.0, "desc": "Tailored for busy schedules and lifestyle constraints"},
            },
            "proof": {
                "metric_case": {"alpha": 27.0, "beta": 63.0, "desc": "Measurable milestone with exact timeframe"},
                "dm_screenshot": {"alpha": 29.0, "beta": 60.0, "desc": "Authentic client DM win + objection overcome"},
            },
            "cta": {
                "low_friction_audit": {"alpha": 34.0, "beta": 58.0, "desc": "Free 10-Min Personalized Audit / Roadmap"},
                "direct_checkout": {"alpha": 18.0, "beta": 74.0, "desc": "Instant Program Enrollment with Guarantee"},
            },
        },
        "behavioral_rules": {
            "hesitation_threshold_sec": 14,
            "best_converting_traffic": "Instagram Reel / ManyChat DM",
        },
    },
    "ig_seller.skincare": {
        "display_name": "Instagram D2C Sellers (Skincare / Boutiques)",
        "total_impressions": 680,
        "total_conversions": 94,
        "archetypes": {
            "hero": {
                "ingredient_truth": {"alpha": 36.0, "beta": 82.0, "desc": "Active efficacy without harsh irritation"},
                "routine_bundle": {"alpha": 41.0, "beta": 76.0, "desc": "3-step targeted kit solving specific concern"},
                "social_viral": {"alpha": 22.0, "beta": 95.0, "desc": "4,800+ repeat orders & tested claim"},
            },
            "proof": {
                "texture_ugc": {"alpha": 38.0, "beta": 79.0, "desc": "Unfiltered 14-day progress + match"},
                "dermat_badge": {"alpha": 29.0, "beta": 88.0, "desc": "Safety badge + sensitive-skin guarantee"},
            },
            "cta": {
                "bundle_cod": {"alpha": 45.0, "beta": 72.0, "desc": "Order Starter Kit (Free Shipping + COD/UPI)"},
                "skin_quiz_offer": {"alpha": 31.0, "beta": 84.0, "desc": "Unlock Custom Routine + Sample"},
            },
        },
        "behavioral_rules": {
            "hesitation_threshold_sec": 10,
            "best_converting_traffic": "Instagram Story Swipe-Up",
        },
    },
    "local.salon": {
        "display_name": "Local Businesses (Salons, Clinics & Studios)",
        "total_impressions": 310,
        "total_conversions": 49,
        "archetypes": {
            "hero": {
                "first_visit_pkg": {"alpha": 26.0, "beta": 54.0, "desc": "Signature service + complimentary consultation"},
                "transformation_local": {"alpha": 21.0, "beta": 59.0, "desc": "Trusted by 900+ local clients with zero wait time"},
                "express_slot": {"alpha": 17.0, "beta": 63.0, "desc": "Same-day appointment availability near you"},
            },
            "proof": {
                "google_rating": {"alpha": 28.0, "beta": 52.0, "desc": "4.9★ Google Verified Reviews + hygiene standard"},
                "bridal_reel_proof": {"alpha": 22.0, "beta": 58.0, "desc": "Before/after studio lookbook"},
            },
            "cta": {
                "whatsapp_slot": {"alpha": 33.0, "beta": 47.0, "desc": "Lock Slot on WhatsApp in 15 Seconds"},
                "deposit_offer": {"alpha": 16.0, "beta": 64.0, "desc": "Claim First-Visit Package"},
            },
        },
        "behavioral_rules": {
            "hesitation_threshold_sec": 12,
            "best_converting_traffic": "Instagram Local Geo-Ad / WhatsApp",
        },
    },
    "creator.educator": {
        "display_name": "Knowledge & Tech/Finance Creators (Smart-Bio + Brand Kit)",
        "total_impressions": 540,
        "total_conversions": 86,
        "archetypes": {
            "hero": {
                "tutorial_vault": {"alpha": 39.0, "beta": 71.0, "desc": "Exact template/workflow featured in today's Reel"},
                "gear_stack": {"alpha": 28.0, "beta": 82.0, "desc": "Curated studio/desk tools with honest breakdown"},
                "brand_media_kit": {"alpha": 33.0, "beta": 65.0, "desc": "Verified audience conversion metrics for sponsors"},
            },
            "proof": {
                "follower_win": {"alpha": 35.0, "beta": 75.0, "desc": "Follower result using creator's template/system"},
                "verified_roi": {"alpha": 31.0, "beta": 69.0, "desc": "Audited CTR, save-rate & past sponsor conversion ROI"},
            },
            "cta": {
                "instant_template": {"alpha": 42.0, "beta": 68.0, "desc": "Grab Template / Preset Pack (Instant UPI)"},
                "book_sponsor_slot": {"alpha": 25.0, "beta": 70.0, "desc": "Lock Integrated Reel + Bio Funnel Campaign"},
            },
        },
        "behavioral_rules": {
            "hesitation_threshold_sec": 11,
            "best_converting_traffic": "YouTube Short / Tutorial Reel Bio Tap",
        },
    },
    "creator.entertainment": {
        "display_name": "Entertainment Creators (Dancers, Skit Makers & Vibe Reels)",
        "total_impressions": 890,
        "total_conversions": 148,
        "archetypes": {
            "hero": {
                "reel_vibe_match": {"alpha": 52.0, "beta": 98.0, "desc": "Exact outfit, sneaker, or viral catchphrase merch from the Reel"},
                "fan_shoutout_gig": {"alpha": 46.0, "beta": 104.0, "desc": "Custom 15-sec birthday roast, dance duet, or hype Reel"},
                "local_skit_sponsor": {"alpha": 34.0, "beta": 88.0, "desc": "Viral Skit-in-a-Box Reel + Geo-Tag package for local brands"},
            },
            "proof": {
                "viral_clip_social": {"alpha": 49.0, "beta": 101.0, "desc": "420K+ organic Reel views & 180+ fan shoutouts delivered"},
                "local_cafe_case": {"alpha": 32.0, "beta": 90.0, "desc": "How a local cafe got 210+ walk-ins from one 18-sec skit"},
            },
            "cta": {
                "micro_gig_upi": {"alpha": 55.0, "beta": 95.0, "desc": "Order ₹199 Custom Roast / Shoutout (48h Delivery)"},
                "book_local_skit": {"alpha": 30.0, "beta": 85.0, "desc": "Book ₹1,499 Local Brand Skit Reel (Escrow Protected)"},
            },
        },
        "behavioral_rules": {
            "hesitation_threshold_sec": 8,
            "best_converting_traffic": "Viral Dance / Skit Reel Bio Click",
        },
    },
}

DEFAULT_VISITOR_PROFILES: Dict[str, Dict[str, Any]] = {
    "visitor_new_anon": {
        "label": "New First-Time Visitor (Cold Cookie)",
        "visits": 0,
        "conversions": 0,
        "hesitation_count": 0,
        "preferred_friction": None,
        "last_elicit_label": None,
        "last_proof_id": None,
        "last_cta_id": None,
    },
    "visitor_ananya_returning": {
        "label": "Returning Visitor — Ananya (Hesitant on Price, Prefers Low-Friction)",
        "visits": 3,
        "conversions": 0,
        "hesitation_count": 2,
        "preferred_friction": "low",
        "last_elicit_label": "First-Time Skin / Hair Session",
        "last_proof_id": "p_google",
        "last_cta_id": "cta_whatsapp",
    },
    "visitor_rohan_buyer": {
        "label": "Repeat Converter — Rohan (Fast Buyer, Direct / High-Intent)",
        "visits": 4,
        "conversions": 2,
        "hesitation_count": 0,
        "preferred_friction": "high",
        "last_elicit_label": "Lose stubborn fat & boost energy",
        "last_proof_id": "p_dm",
        "last_cta_id": "cta_direct",
    },
}


class NicheRepository:
    def __init__(self, filepath: str = REPO_FILE):
        self.filepath = filepath
        self.state = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for k, v in DEFAULT_NICHE_PRIORS.items():
                        if k not in data.get("niches", {}):
                            data["niches"][k] = json.loads(json.dumps(v))
                    if "visitor_profiles" not in data:
                        data["visitor_profiles"] = json.loads(json.dumps(DEFAULT_VISITOR_PROFILES))
                    return data
            except Exception:
                pass
        initial = {
            "niches": json.loads(json.dumps(DEFAULT_NICHE_PRIORS)),
            "pages": {},
            "visitor_profiles": json.loads(json.dumps(DEFAULT_VISITOR_PROFILES)),
            "observability_log": [],
        }
        self._save(initial)
        return initial

    def _save(self, data: Dict[str, Any] = None) -> None:
        if data is not None:
            self.state = data
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)

    def reset_to_defaults(self) -> None:
        self._save({
            "niches": json.loads(json.dumps(DEFAULT_NICHE_PRIORS)),
            "pages": {},
            "visitor_profiles": json.loads(json.dumps(DEFAULT_VISITOR_PROFILES)),
            "observability_log": [],
        })

    def get_visitor_profile(self, visitor_id: str) -> Dict[str, Any]:
        return self.state.setdefault("visitor_profiles", {}).setdefault(
            visitor_id,
            {
                "label": visitor_id,
                "visits": 0,
                "conversions": 0,
                "hesitation_count": 0,
                "preferred_friction": None,
                "last_elicit_label": None,
                "last_proof_id": None,
                "last_cta_id": None,
            },
        )

    def record_micro_elicit_memory(self, visitor_id: str, elicit_option: Dict[str, Any]) -> None:
        prof = self.get_visitor_profile(visitor_id)
        prof["last_elicit_label"] = elicit_option.get("label")
        if elicit_option.get("boost_proof_id"):
            prof["last_proof_id"] = elicit_option["boost_proof_id"]
        if elicit_option.get("boost_cta_id"):
            prof["last_cta_id"] = elicit_option["boost_cta_id"]
        self._save()

    def get_niche_priors(self, niche_key: str) -> Dict[str, Any]:
        return self.state["niches"].get(niche_key, self.state["niches"]["coach.fitness"])

    def register_page(self, page_graph: Dict[str, Any]) -> None:
        pid = page_graph["page_id"]
        self.state["pages"][pid] = page_graph
        self._save()

    def get_page(self, page_id: str) -> Dict[str, Any]:
        return self.state["pages"].get(page_id)

    def list_pages(self) -> List[str]:
        return list(self.state["pages"].keys())

    def select_adaptive_experience(
        self,
        page_graph: Dict[str, Any],
        context: Dict[str, Any],
        explore: bool = True,
    ) -> Tuple[Dict[str, Any], List[str]]:
        """
        3-Level Adaptation:
        1) Individual Returning-Visitor Profile Memory
        2) Current-Session Signals (Intent, Micro-Elicit, Price Hesitation)
        3) Page + Niche Contextual Bandit (Thompson Sampling) & Guardrails
        """
        traces: List[str] = []
        blocks = page_graph["blocks"]
        traffic = context.get("traffic_source", "Direct / Bio Link")
        intent = context.get("intent_tag", "general")
        hesitating = context.get("hesitating_on_price", False)
        elicit_choice = context.get("micro_elicit_choice")
        visitor_id = context.get("visitor_id", "visitor_new_anon")
        v_prof = self.get_visitor_profile(visitor_id)

        if v_prof.get("visits", 0) > 0:
            traces.append(
                f"Visitor Memory ({visitor_id}): Returning guest (visits={v_prof['visits']}, "
                f"conversions={v_prof['conversions']}, preferred_friction={v_prof.get('preferred_friction') or 'adaptive'})."
            )

        # 1. Select Hero
        chosen_hero = None
        for h in blocks["hero"]:
            if intent != "general" and intent in h.get("intent_tags", []):
                chosen_hero = h
                traces.append(f"Intent Match ({traffic} → '{intent}'): Locked Hero '{h['id']}' [{h['archetype']}].")
                break
        if not chosen_hero:
            chosen_hero = self._thompson_pick(blocks["hero"], explore)
            rate = round(chosen_hero["alpha"] / (chosen_hero["alpha"] + chosen_hero["beta"]) * 100, 1)
            traces.append(f"Bandit Draw (Est. CVR {rate}%): Selected Hero '{chosen_hero['id']}' [{chosen_hero['archetype']}].")

        # 2. Select Proof (Current Micro-Elicit > Brand Sponsor > Returning Visitor Proof Memory > Bandit)
        chosen_proof = None
        if elicit_choice and elicit_choice.get("boost_proof_id"):
            target_pid = elicit_choice["boost_proof_id"]
            chosen_proof = next((p for p in blocks["proof"] if p["id"] == target_pid), None)
            if chosen_proof:
                traces.append(f"Micro-Elicit Override ('{elicit_choice['label']}'): Swapped Proof to '{chosen_proof['id']}'.")
        if not chosen_proof and intent == "brand_sponsor":
            sponsor_proof = [p for p in blocks["proof"] if p.get("audience") == "sponsor"]
            if sponsor_proof:
                chosen_proof = sponsor_proof[0]
                traces.append(f"Brand Sponsor Mode: Surfaced Verified ROI Proof '{chosen_proof['id']}'.")
        if not chosen_proof and v_prof.get("last_proof_id"):
            mem_proof = next((p for p in blocks["proof"] if p["id"] == v_prof["last_proof_id"]), None)
            if mem_proof:
                chosen_proof = mem_proof
                traces.append(f"Personalization Memory: Restored preferred proof '{mem_proof['id']}' for {visitor_id}.")
        if not chosen_proof:
            chosen_proof = self._thompson_pick(blocks["proof"], explore)
            traces.append(f"Bandit Draw: Selected Proof '{chosen_proof['id']}' [{chosen_proof['archetype']}].")

        # 3. Select CTA (Micro-Elicit > Brand Sponsor > Live Hesitation > Returning Visitor Friction/CTA Memory > Bandit)
        chosen_cta = None
        if elicit_choice and elicit_choice.get("boost_cta_id"):
            target_cid = elicit_choice["boost_cta_id"]
            chosen_cta = next((c for c in blocks["cta"] if c["id"] == target_cid), None)
            if chosen_cta:
                traces.append(f"Micro-Elicit Override ('{elicit_choice['label']}'): Routed CTA to '{chosen_cta['id']}'.")

        if not chosen_cta and intent == "brand_sponsor":
            sponsor_cta = [c for c in blocks["cta"] if c.get("audience") == "sponsor"]
            if sponsor_cta:
                chosen_cta = sponsor_cta[0]
                traces.append(f"Brand Sponsor Mode: Routed to Collab Booking CTA '{chosen_cta['id']}'.")

        if not chosen_cta and hesitating:
            low_fric = [c for c in blocks["cta"] if c.get("friction") == "low"]
            if low_fric:
                chosen_cta = low_fric[0]
                traces.append(f"Hesitation Signal (>8–12s dwell): Shifted to low-friction CTA '{chosen_cta['id']}'.")

        if not chosen_cta and v_prof.get("preferred_friction"):
            pref_matches = [c for c in blocks["cta"] if c.get("friction") == v_prof["preferred_friction"]]
            if pref_matches:
                chosen_cta = pref_matches[0]
                traces.append(
                    f"Personalization Memory ({v_prof['preferred_friction']} friction): Matched CTA '{chosen_cta['id']}' for {visitor_id}."
                )

        if not chosen_cta:
            chosen_cta = self._thompson_pick(blocks["cta"], explore)
            traces.append(f"Bandit Draw: Selected CTA '{chosen_cta['id']}' [{chosen_cta['archetype']}].")

        # 4. Deterministic Guardrail Strip (triggers on live hesitation OR chronic past hesitation for returning visitor)
        guardrails = page_graph.get("guardrails", {})
        show_reassurance = False
        reassurance_text = ""
        chronic_hesitant = (not hesitating) and (v_prof.get("hesitation_count", 0) >= 2) and (v_prof.get("conversions", 0) == 0)

        if hesitating or chronic_hesitant:
            show_reassurance = True
            trigger_reason = "Live hesitation signal" if hesitating else f"Returning visitor hesitation history ({v_prof['hesitation_count']} prior bounces)"
            if guardrails.get("allow_discount_banner"):
                reassurance_text = guardrails.get(
                    "approved_reassurance_copy",
                    "Special Session Perk: Priority Onboarding + Free Bonus Included",
                )
                traces.append(f"Policy Guardrail Approved ({trigger_reason}): Surfaced perk within margin floor.")
            else:
                reassurance_text = guardrails.get(
                    "approved_reassurance_copy",
                    "100% Escrow & Transparency Protection · Zero Hidden Fees",
                )
                traces.append(f"Policy Guardrail Enforced ({trigger_reason}): Discount locked; surfaced trust protection.")

        selected = {
            "hero": chosen_hero,
            "proof": chosen_proof,
            "cta": chosen_cta,
            "show_reassurance": show_reassurance,
            "reassurance_text": reassurance_text,
        }
        return selected, traces

    def _thompson_pick(self, variants: List[Dict[str, Any]], explore: bool) -> Dict[str, Any]:
        if not explore:
            return max(variants, key=lambda v: v["alpha"] / (v["alpha"] + v["beta"]))
        best_v = variants[0]
        best_sample = -1.0
        for v in variants:
            sample = random.betavariate(max(v["alpha"], 1.0), max(v["beta"], 1.0))
            if sample > best_sample:
                best_sample = sample
                best_v = v
        return best_v

    def record_outcome(
        self,
        page_id: str,
        selected: Dict[str, Any],
        converted: bool,
        context: Dict[str, Any],
        traces: List[str],
    ) -> None:
        """
        Updates ALL THREE learning layers:
        1) Individual visitor profile memory
        2) Client page block bandit weights
        3) Shared cross-client Niche Repository priors
        """
        page = self.state["pages"].get(page_id)
        if not page:
            return

        visitor_id = context.get("visitor_id", "visitor_new_anon")
        hesitating = context.get("hesitating_on_price", False)
        v_prof = self.get_visitor_profile(visitor_id)
        v_prof["visits"] = v_prof.get("visits", 0) + 1
        if converted:
            v_prof["conversions"] = v_prof.get("conversions", 0) + 1
            v_prof["preferred_friction"] = selected["cta"].get("friction", "low")
        else:
            if hesitating:
                v_prof["hesitation_count"] = v_prof.get("hesitation_count", 0) + 1
                v_prof["preferred_friction"] = "low"
        v_prof["last_proof_id"] = selected["proof"]["id"]
        v_prof["last_cta_id"] = selected["cta"]["id"]
        if context.get("micro_elicit_choice"):
            v_prof["last_elicit_label"] = context["micro_elicit_choice"].get("label")

        niche_key = page["niche_path"]
        niche = self.state["niches"].get(niche_key)

        page["stats"]["impressions"] += 1
        if converted:
            page["stats"]["conversions"] += 1
        if niche:
            niche["total_impressions"] += 1
            if converted:
                niche["total_conversions"] += 1

        for slot in ("hero", "proof", "cta"):
            chosen_block = selected[slot]
            for b in page["blocks"][slot]:
                if b["id"] == chosen_block["id"]:
                    if converted:
                        b["alpha"] += 1.0
                    else:
                        b["beta"] += 0.25

            arch = chosen_block.get("archetype")
            if niche and arch in niche["archetypes"].get(slot, {}):
                if converted:
                    niche["archetypes"][slot][arch]["alpha"] += 1.0
                else:
                    niche["archetypes"][slot][arch]["beta"] += 0.25

        self.state["observability_log"].insert(
            0,
            {
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "page_id": page_id,
                "visitor": visitor_id,
                "niche": niche_key,
                "traffic": context.get("traffic_source", "Direct"),
                "outcome": "CONVERTED ✅" if converted else "BOUNCED / VIEWED",
                "blocks": f"{selected['hero']['id']} + {selected['proof']['id']} + {selected['cta']['id']}",
                "traces": traces,
            },
        )
        self.state["observability_log"] = self.state["observability_log"][:40]
        self._save()